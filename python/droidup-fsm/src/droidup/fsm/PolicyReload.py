# 加载相对路径
import sys
import os
script_path = os.path.dirname(__file__)
sys.path.append(os.path.join(script_path))

# 配置日志记录
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("PolicyReload")

from typing import Dict, List, Type, Optional, Any
from types import ModuleType
import importlib.util

# 你的基类（假设用户会传入）
from droidup.client.legbase import LegBase
from droidup.client.armbase import ArmBase

def _load_module_from_path(module_name: str, file_path: str, extra_paths: List[str] = None) -> Optional[ModuleType]:
    """
    终极动态加载函数
    完美支持用户模块内部的相对导入和任意本地包导入（如 common、utils、config 等）
    """
    file_path = os.path.abspath(file_path)
    if not os.path.isfile(file_path):
        logger.error(f"文件不存在: {file_path}")
        return None

    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        logger.error(f"无法创建 spec: {file_path}")
        return None

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module

    # ==================== 关键修复：临时插入用户项目的路径 ====================
    # 1. 把模块所在目录加入 sys.path（支持 from .xxx import）
    module_dir = os.path.dirname(file_path)
    # 2. 把 policy 目录的父目录也加入（支持 from common.xxx import）
    policy_parent = os.path.dirname(os.path.abspath(file_path)).rsplit(os.sep, 2)[0]  # 上上层

    paths_to_add = [module_dir]
    if policy_parent not in ('', '/'):
        paths_to_add.append(policy_parent)

    if extra_paths:
        paths_to_add.extend([os.path.abspath(p) for p in extra_paths])

    # 去重并插入到最前面（优先级最高）
    for p in reversed(paths_to_add):
        if p not in sys.path:
            sys.path.insert(0, p)

    try:
        spec.loader.exec_module(module)
        logger.debug(f"成功加载模块: {file_path}")
        return module

    except Exception as e:
        logger.error(f"动态加载失败 {file_path}: {e}", exc_info=True)
        # 清理残留
        sys.modules.pop(module_name, None)
        return None

    finally:
        # 重要：加载完后移除我们临时加的路径，防止污染全局
        for p in paths_to_add:
            sys.path[:] = [x for x in sys.path if x != p]


class PolicyReload:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(
        self,
        policy_dir: str = "policy",
        verbose: bool = True,
        state_cmd: Optional[Any] = None,
        legbase: Optional[Any] = None,
        armbase: Optional[Any] = None,
        extra_search_paths: List[str] = None,   # 新增：用户可以额外指定搜索路径
    ):
        if self._initialized:
            return

        # 智能解析 policy_dir（支持相对路径）
        if not os.path.isabs(policy_dir):
            caller_dir = os.path.dirname(sys._getframe(1).f_code.co_filename)
            candidate = os.path.join(caller_dir, policy_dir)
            if os.path.isdir(candidate):
                policy_dir = candidate
            policy_dir = os.path.abspath(policy_dir)

        if not os.path.isdir(policy_dir):
            raise RuntimeError(f"policy 目录不存在: {policy_dir}")

        self.policy_dir = policy_dir
        self.verbose = verbose
        self.state_cmd = state_cmd
        self.legbase = legbase
        self.armbase = armbase
        self.extra_search_paths = extra_search_paths or []

        self._available_classes: Dict[str, Type] = {}
        self._instances: Dict[str, Any] = {}

        if verbose:
            logger.info(f"[PolicyReload] 初始化成功 → {policy_dir}")

        self._initialized = True

    def scan(self) -> List[str]:
        self._available_classes.clear()

        for folder_name in os.listdir(self.policy_dir):
            folder_path = os.path.join(self.policy_dir, folder_name)
            if not os.path.isdir(folder_path):
                continue
            py_file = os.path.join(folder_path, f"{folder_name}.py")
            if not os.path.isfile(py_file):
                continue

            safe_module_name = f"__policy_{folder_name}_{hash(py_file) & 0xFFFFFF:x}"

            module = _load_module_from_path(
                safe_module_name,
                py_file,
                extra_paths=self.extra_search_paths + [os.path.dirname(self.policy_dir)]  # 自动加 policy 的父目录
            )

            if not module:
                continue

            cls = getattr(module, folder_name, None)
            if not cls or not isinstance(cls, type) or not issubclass(cls, object):
                continue

            self._available_classes[cls.__name__] = cls
            self._available_classes[cls.__name__.lower()] = cls
            short = cls.__name__.replace("FSMState", "").replace("State", "")
            if short:
                self._available_classes[short] = cls
                self._available_classes[short.lower()] = cls

            if self.verbose:
                logger.info(f"成功加载状态 → {cls.__name__}")

        if self.verbose:
            logger.info(f"扫描完成，发现 {len(self._available_classes)} 个状态类")
        return list(self._available_classes.keys())

    def preload(self):
        self.scan()
        for name, cls in list(self._available_classes.items()):
            if not name[0].isupper():
                continue
            try:
                instance = cls(state_cmd=self.state_cmd, legbase=self.legbase, armbase=self.armbase)
                self._instances[name] = instance
                if self.verbose:
                    logger.info(f"预加载实例 → {name}")
            except Exception as e:
                logger.error(f"实例化失败 {name}: {e}", exc_info=True)

    def get(self, name: str):
        if not self._instances:
            self.preload()
        for k, cls in self._available_classes.items():
            if k.lower() == name.lower():
                orig_name = cls.__name__
                return self._instances[orig_name]
        raise KeyError(f"状态未找到: {name}")

    def list_available(self):
        self.scan()
        return [k for k in self._available_classes if k[0].isupper()]

    def reload(self, name: str = None):
        if name:
            to_del = [k for k, v in self._available_classes.items() if k.lower() == name.lower()]
            for k in to_del:
                self._available_classes.pop(k, None)
                self._instances.pop(k, None)
        else:
            self._available_classes.clear()
            self._instances.clear()
        logger.info(f"热重载完成 → {name or '全部'}")
        self.preload()

    def run_test(self) -> None:
        """一键测试所有状态"""
        print("=" * 80)
        print("           PolicyReload 完整测试 (SDK 版)")
        print("=" * 80)
        print(f"policy 目录: {self.policy_dir}")
        print(f"发现状态: {self.list_available()}\n")
        self.preload()

        print("开始逐个执行测试...\n")
        for name in self.list_available():
            try:
                state = self.get(name)
                print(f"执行 → {state.__class__.__name__}")
                state.run()
            except Exception as e:
                print(f"执行失败 {name}: {e}")
            print("─" * 80)

        print("所有测试完成！")


