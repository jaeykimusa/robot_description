# Unitree Go2 robot models

Use **`go2_matched.urdf` for Pinocchio trajectory optimization** and **`go2.xml` for MuJoCo simulation and visualization**. Both describe a 15.206408 kg robot with 12 actuated joints. All 13 massive links agree in mass, center of mass, and inertia when expressed in the same link frame. The joint axes, joint offsets, four foot frames, and foot collision spheres also agree. This lets the optimizer and simulator use the same geometry for takeoff and landing.

| URDF | What distinguishes it |
|---|---|
| `go2_matched.urdf` | 17 links, including four fixed foot frames such as `FL_foot`. Includes collision geometry and uses the same joint names as the XML. Visual meshes are provided by the MuJoCo model. |
| `go2.urdf` | 13 links with visual meshes. Same total mass, but the inertia tensors omit the XML’s inertia-frame rotations. Each foot collision sphere is 0.426 m down the calf, twice the XML offset of 0.213 m. |
| `go2_EEs.urdf` | 42 links, including separate feet, rotors, and sensor frames. The foot geometry agrees with the XML, but the model weighs 16.087 kg and uses different joint names and speed limits. |

### Dimensions and masses

Values below come from `go2_matched.urdf`. Joint origins give distances between frames. Collision geometry gives the dimensions of the shapes used for contact.

| Parameter | Model value | Where to read it in the URDF |
|---|---:|---|
| Total mass | 15.206408 kg | Sum every `link/inertial/mass` value |
| Base mass | 6.921 kg | `base_link/inertial/mass` within the named link |
| Hip / thigh / calf mass, per leg | 0.678 / 1.152 / 0.241352 kg | Each leg link’s `inertial/mass` |
| Torso collision box, length × width × height | 0.3762 × 0.0935 × 0.114 m | `base_link` → `collision/geometry/box` → `size` |
| Hip joint spacing, front–rear / left–right | 0.3868 / 0.0930 m | Hip joint origins at x = ±0.1934 m and y = ±0.0465 m |
| Hip to thigh joint | 0.0955 m lateral | Thigh joint’s `origin xyz` |
| Thigh to calf joint | 0.213 m | Calf joint’s `origin xyz` |
| Calf joint to foot frame | 0.213 m | Fixed foot joint’s `origin xyz` |
| Foot collision sphere | Radius 0.022 m | Calf link’s `collision/geometry/sphere`. Its center is 0.002 m behind the foot frame along local x. |

The torso box covers the central body. The full robot’s overall dimensions also depend on its head geometry and leg posture.

### Joint limits

Read each revolute joint’s `<limit>` element. The `lower` and `upper` values are angles in radians, `effort` is the maximum torque magnitude in N·m, and `velocity` is the maximum speed in rad/s.

| Joint | Angle range (rad) | Torque range (N·m) | URDF speed limit (rad/s) |
|---|---:|---:|---:|
| Hip abduction/adduction, all legs | −1.0472 to 1.0472 | ±23.7 | 10 |
| Thigh, front legs | −1.5708 to 3.4907 | ±23.7 | 10 |
| Thigh, rear legs | −0.5236 to 4.5379 | ±23.7 | 10 |
| Calf, all legs | −2.7227 to −0.83776 | ±45.43 | 10 |

The XML uses the same angle and motor torque bounds. It specifies joint armature of 0.01 and its own contact settings. The 10 rad/s speed bound is declared only in the URDF. Account for these differences when comparing optimized torques with simulation results.

### Read the parameters in Python

Run this from the directory containing the URDF. It reads the file directly using the Python standard library.

```python
import math
import xml.etree.ElementTree as ET

robot = ET.parse("go2_matched.urdf").getroot()
masses = robot.findall("link/inertial/mass")
print("Total mass (kg):", sum(float(m.get("value")) for m in masses))

base = robot.find("link[@name='base_link']")
print("Torso box L/W/H (m):", base.find("collision/geometry/box").get("size"))

for joint in robot.findall("joint"):
    offset = tuple(map(float, joint.find("origin").get("xyz").split()))
    print(joint.get("name"), "parent-to-child offset (m):", offset,
          "distance (m):", round(math.hypot(*offset), 5))
    if joint.get("type") == "revolute":
        print("  Joint limits:", joint.find("limit").attrib)
```
