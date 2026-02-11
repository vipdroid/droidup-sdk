# 加载相对路径
import sys
import os
script_path = os.path.dirname(__file__)
sys.path.append(os.path.join(script_path))

class StateAndCmd:
    def __init__(self):
        # web command
        self.status_cmd_data   = None  # 状态数据
        self.pico_control_data = None  # pico 控制数据

        # leg command
        self.leg_x_vel_cmd   = 0 # 双足速度指令 单位m/s
        self.leg_y_vel_cmd   = 0 # 双足速度指令 单位m/s
        self.leg_yaw_vel_cmd = 0 # 双足速度指令 单位rad/s
        self.gait_frequency  = 0    # 步态频率

        # arm command
        self.arm_vel_cmd = None
        self.arm_action_name = None

        # robot current status 
        self.cur_robot_status = "INVALID"
        self.cur_leg_status = None
        self.cur_arm_status = None
        self.cur_head_status = None
        

