import os
import mujoco as mj
import pinocchio as pin

from importlib import resources


class Go2:
    def __init__(self, mujoco=True, pinocchio=True):
        # robot param
        self.name = "Go2"

        # init file paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.xmlScenePath = os.path.join(
            current_dir, "go2", "scene.xml"
        )
        self.urdfModelPath = os.path.join(
            current_dir, "go2", "go2_matched.urdf"
        )

        # init model attributes
        self.mjModel = None
        self.mjData = None
        self.pinModel = None
        self.pinRobot = None
        self.pinData = None

        # init mujoco
        if mujoco:
            self._init_mujoco()
        # init pinocchio
        if pinocchio:
            self._init_pinocchio()

    def _init_mujoco(self):
        if not os.path.isfile(self.xmlScenePath):
            raise FileNotFoundError(
                f"Mujoco scene file not found: {self.xmlScenePath}"
            )
        self.mjModel = mj.MjModel.from_xml_path(self.xmlScenePath)
        self.mjData = mj.MjData(self.mjModel)

    def _init_pinocchio(self):
        if not os.path.isfile(self.urdfModelPath):
            raise FileNotFoundError(
                f"Pinocchio urdf file not found: {self.urdfModelPath}"
            )
        
        urdfJointModel = pin.JointModelComposite(2)
        urdfJointModel.addJoint(pin.JointModelTranslation())
        urdfJointModel.addJoint(pin.JointModelSphericalZYX())

        self.pinModel = pin.buildModelFromUrdf(
            self.urdfModelPath,
            urdfJointModel
        )
        self.pinRobot = pin.RobotWrapper(self.pinModel)
        self.pinData = self.pinModel.createData()

    # mujoco getters
    def getMujocoModel(self):
        return self.mjModel
    def getMujocoData(self):
        return self.mjData

    # pin getters
    def getPinocchioModel(self):
        return self.pinModel
    def getPinocchioRobot(self):
        return self.pinRobot
    def getPinocchioData(self):
        return self.pinData

    # file path getters
    def getXmlScenePath(self):
        return self.xmlScenePath

    def getUrdfModelPath(self):
        return self.urdfModelPath


# go2 = Go2(mujoco=True, pinocchio=False)
# print(go2.getXmlScenePath())
# print(go2.getUrdfPath())
# print(go2.getPinocchioRobot())