
from droidup.client.legbase import LegBase
from droidup.client.armbase import ArmBase
from droidup.fsm.StateAndCom import *
from droidup.fsm.PolicyReload import *

state_cmd = StateAndCmd()
legbase = LegBase(_host="localhost", _port=50051)
armbase = ArmBase(_host="localhost", _port=50052)

manager = PolicyReload(
    policy_dir="./policy",  # 绝对路径也 OK
    # policy_dir="./behaviors/policy"                 # 相对路径也 OK
    state_cmd=state_cmd,
    legbase=legbase,
    armbase=armbase,
    verbose=True,
)

manager.run_test()

import time
while True:
    time.sleep(1)
