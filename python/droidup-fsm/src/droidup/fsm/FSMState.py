
class FSMState:
    def __init__(self):
        self.name_str = "INVALID"

    def enter(self):
        raise NotImplementedError("enter() function must be implement!")
    
    def run(self):
        raise NotImplementedError("run() function must be implement!")
    
    def send_cmd(self):
        raise NotImplementedError("send_cmd() function must be implement!")
    
    def exit(self):
        raise NotImplementedError("exit() function must be implement!")
    
    def checkChange(self):
        # joystick callback
        raise NotImplementedError("checkChange() function must be implement!")
        