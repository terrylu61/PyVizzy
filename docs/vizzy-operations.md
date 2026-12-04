# Vizzy operation samples

Source: TestVizzy-info.xml, November 29, 2026. The table records 63 observed
block variants across 15 instruction tags. Inputs are sample constants in
XML child order. Their types and values describe this save, not the full range
accepted by the game. This inventory does not imply compiler support.
Editor positions and block IDs are omitted.

| Tag | Style | Selector | Ordered sample inputs |
| --- | --- | --- | --- |
| `Event` | `flight-start` | `event=FlightStart` | — |
| `WaitSeconds` | `wait-seconds` | — | `number=1` |
| `WaitUntil` | `wait-until` | — | `bool=false` |
| `ActivateStage` | `activate-stage` | — | — |
| `SetInput` | `set-input` | `input=roll` | `number=0` |
| `SetInput` | `set-input` | `input=pitch` | `number=0` |
| `SetInput` | `set-input` | `input=yaw` | `number=0` |
| `SetInput` | `set-input` | `input=throttle` | `number=0` |
| `SetInput` | `set-input` | `input=brake` | `number=0` |
| `SetInput` | `set-input` | `input=slider1` | `number=0` |
| `SetInput` | `set-input` | `input=slider2` | `number=0` |
| `SetInput` | `set-input` | `input=slider3` | `number=0` |
| `SetInput` | `set-input` | `input=slider4` | `number=0` |
| `SetInput` | `set-input` | `input=translateForward` | `number=0` |
| `SetInput` | `set-input` | `input=translateRight` | `number=0` |
| `SetInput` | `set-input` | `input=translateUp` | `number=0` |
| `SetInput` | `set-input` | `input=translationMode` | `number=0` |
| `SetTargetHeading` | `set-heading` | `property=heading` | `number=0` |
| `SetTargetHeading` | `set-heading` | `property=pitch` | `number=0` |
| `SetTargetHeading` | `set-heading` | `property=pid-pitch` | `text=(0, 0, 1)` |
| `SetTargetHeading` | `set-heading` | `property=pid-roll` | `text=(0, 0, 1)` |
| `SetTarget` | `set-target` | — | `text=name` |
| `SetActivationGroup` | `set-ag` | — | `number=1`, `bool=true` |
| `LockNavSphere` | `lock-nav-sphere` | `indicatorType=None` | — |
| `LockNavSphere` | `lock-nav-sphere` | `indicatorType=Prograde` | — |
| `LockNavSphere` | `lock-nav-sphere` | `indicatorType=Retrograde` | — |
| `LockNavSphere` | `lock-nav-sphere` | `indicatorType=Target` | — |
| `LockNavSphere` | `lock-nav-sphere` | `indicatorType=BurnNode` | — |
| `LockNavSphere` | `lock-nav-sphere` | `indicatorType=Current` | — |
| `LockNavSphere` | `lock-nav-sphere-vector` | `indicatorType=Vector` | `vector=(0, 0, 1)` |
| `SetTimeMode` | `set-time-mode` | `mode=Paused` | — |
| `SetTimeMode` | `set-time-mode` | `mode=SlowMotion` | — |
| `SetTimeMode` | `set-time-mode` | `mode=Normal` | — |
| `SetTimeMode` | `set-time-mode` | `mode=FastForward` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp1` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp2` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp3` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp4` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp5` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp6` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp7` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp8` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp9` | — |
| `SetTimeMode` | `set-time-mode` | `mode=TimeWarp10` | — |
| `SetCameraProperty` | `set-camera` | `property=rotationX` | `number=100` |
| `SetCameraProperty` | `set-camera` | `property=rotationY` | `number=100` |
| `SetCameraProperty` | `set-camera` | `property=tilt` | `number=100` |
| `SetCameraProperty` | `set-camera` | `property=zoom` | `number=100` |
| `SetCameraProperty` | `set-camera` | `property=mode` | `number=100` |
| `SetCameraProperty` | `set-camera` | `property=modeIndex` | `number=100` |
| `SetCameraProperty` | `set-camera` | `property=targetOffset` | `number=100` |
| `SetCraftProperty` | `set-part` | `property=Part.SetActivated` | `number=0`, `number=0` |
| `SetCraftProperty` | `set-part` | `property=Part.SetFocused` | `number=0`, `number=0` |
| `SetCraftProperty` | `set-part` | `property=Part.SetName` | `number=0`, `number=0` |
| `SetCraftProperty` | `set-part` | `property=Part.SetExplode` | `number=0`, `number=0` |
| `SetCraftProperty` | `set-part` | `property=Part.FuelTransfer` | `number=0`, `number=0` |
| `SwitchCraft` | `switch-craft` | — | `number=0` |
| `PlayBeep` | `play-beep-waveform` | `waveform=Sine` | `number=1000`, `number=1`, `number=2` |
| `PlayBeep` | `play-beep-waveform` | `waveform=Triangle` | `number=1000`, `number=1`, `number=2` |
| `PlayBeep` | `play-beep-waveform` | `waveform=Saw` | `number=1000`, `number=1`, `number=2` |
| `PlayBeep` | `play-beep-waveform` | `waveform=Square` | `number=1000`, `number=1`, `number=2` |
| `PlayBeep` | `play-beep-waveform` | `waveform=Noise` | `number=1000`, `number=1`, `number=2` |
| `Speak` | `speak` | — | `text=text`, `number=0`, `number=0` |
