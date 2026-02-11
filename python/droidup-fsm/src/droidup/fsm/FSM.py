# 加载相对路径
import sys
import os
script_path = os.path.dirname(__file__)
sys.path.append(os.path.join(script_path))

# 配置日志记录
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("FSM")

from enum import Enum, unique
import json

from droidup.client.legbase import LegBase
from droidup.client.armbase import ArmBase
from FSMState import FSMState
from StateAndCom import StateAndCmd
from PolicyReload import PolicyReload

@unique
class FSMMode(Enum):
    CHANGE = 1
    NORMAL = 2

class FSM:
    def __init__(self, policy_dir: str = "policy", verbose: bool = True, fsm_conf: str = "FSM_config.json", 
                 state_cmd:StateAndCmd = None, legbase:LegBase = None, armbase:ArmBase = None):
        
        # load FSM config
        FSM_state_table = json.load(open(fsm_conf))
        self.FSMCommand = FSM_state_table["FSMCommand"] # 状态触发条件
        self.FSMStateName = FSM_state_table["FSMStateName"]  # 状态名称 必须和 加载的状态文件名一致 除了INVALID
        self.FSMChangeState = FSM_state_table["ChangeState"] # 状态转换目标
        AutoInit = FSM_state_table["AutoInit"] # 默认初始状态

        # load Ppolicy mode file
        self.policy_reload = PolicyReload(
                            policy_dir=policy_dir,  # 绝对路径和相对路径都OK
                            state_cmd=state_cmd,
                            legbase=legbase,
                            armbase=armbase,
                            verbose=True)
        self.policy_all = self.policy_reload.list_available()
        self.cur_policy : FSMState = self.policy_reload.get(AutoInit)
        self.FSMmode   = FSMMode.NORMAL
        self.state_cmd = state_cmd
        print("current policy is ", self.cur_policy.name_str)
        
    def run(self):
        if(self.FSMmode == FSMMode.NORMAL): 
            self.cur_policy.run()
            next_policy_name = self.check_policy() # 检查是否需要切换状态
            if next_policy_name is not None:
                logger.info("Switch start to %s" % self.cur_policy.name_str)
                self.cur_policy.exit()
                self.cur_policy = self.policy_reload.get(next_policy_name)
                self.FSMmode = FSMMode.CHANGE
                
        elif(self.FSMmode == FSMMode.CHANGE):
            self.cur_policy.enter()
            logger.info("Switch end to %s" % self.cur_policy.name_str)
            self.FSMmode = FSMMode.NORMAL
            self.state_cmd.status_cmd_data = "INVALID"
            next_policy_name = None
            self.cur_policy.run()
        self.cur_policy.send_cmd()

    def check_policy(self) -> None:
        if self.state_cmd.status_cmd_data != "INVALID" and self.state_cmd.status_cmd_data is not None:
            if self.FSMChangeState.get(self.cur_policy.name_str) is not None:
                if self.state_cmd.status_cmd_data in self.FSMCommand :
                    current_change_table = self.FSMChangeState[self.cur_policy.name_str]
                    result = next(
                        ( (i, item) for i, item in enumerate(current_change_table) 
                        if isinstance(item, str) and self.state_cmd.status_cmd_data in item 
                        ), None)
                    if result is not None:
                        index, value = result
                        next_policy_name = self.FSMStateName[index]
                        logger.info(f"状态 {self.cur_policy.name_str} 下指令 {self.state_cmd.status_cmd_data} 的转换目标为 {next_policy_name}")
                        return next_policy_name
                    else :
                        logger.warning(f"状态 {self.cur_policy.name_str} 下未定义状态 {self.state_cmd.status_cmd_data} 的转换")
                        self.state_cmd.status_cmd_data = "INVALID"
                else:
                    logger.error(f"{self.state_cmd.status_cmd_data} is not in FSMCommand {self.FSMCommand}")   
            else:
                logger.error(f"未定义状态转换表: {self.cur_policy.name_str}")
        return None

    
        