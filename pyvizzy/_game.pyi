from typing import Any, Literal, overload

_Query0 = Literal[
    "Altitude.AGL",
    "Altitude.ASL",
    "Atmosphere.AirDensity",
    "Atmosphere.AirPressure",
    "Atmosphere.Composition",
    "Atmosphere.Elements",
    "Atmosphere.SpeedOfSound",
    "Atmosphere.Temperature",
    "Fuel.AllStages",
    "Fuel.Battery",
    "Fuel.FuelInStage",
    "Fuel.Mono",
    "Input.Brake",
    "Input.Pitch",
    "Input.Roll",
    "Input.Slider1",
    "Input.Slider2",
    "Input.Slider3",
    "Input.Slider4",
    "Input.Throttle",
    "Input.TranslateForward",
    "Input.TranslateRight",
    "Input.TranslateUp",
    "Input.TranslationMode",
    "Input.Yaw",
    "Misc.CameraPointing",
    "Misc.CameraPosition",
    "Misc.CameraUp",
    "Misc.Grounded",
    "Misc.NumStages",
    "Misc.PidPitch",
    "Misc.PidRoll",
    "Misc.SolarRadiation",
    "Misc.Stage",
    "Name.Craft",
    "Nav.AngleOfAttack",
    "Nav.AutopilotPitch",
    "Nav.BankAngle",
    "Nav.CraftDirection",
    "Nav.CraftHeading",
    "Nav.CraftRight",
    "Nav.CraftUp",
    "Nav.East",
    "Nav.North",
    "Nav.Pitch",
    "Nav.Position",
    "Nav.SideSlip",
    "Orbit.Apoapsis",
    "Orbit.Eccentricity",
    "Orbit.Inclination",
    "Orbit.Periapsis",
    "Orbit.Period",
    "Orbit.Planet",
    "Orbit.TimeToApoapsis",
    "Orbit.TimeToPeriapsis",
    "Performance.Mass",
    "Performance.MaxActiveEngineThrust",
    "Target.Name",
    "Target.Planet",
    "Target.Position",
    "Target.Velocity",
    "Time.FrameDeltaTime",
    "Time.RealTime",
    "Time.TimeSinceLaunch",
    "Time.TotalTime",
    "Time.WarpAmount",
    "Vel.Acceleration",
    "Vel.AngularVelocity",
    "Vel.Drag",
    "Vel.Gravity",
    "Vel.LateralSurfaceVelocity",
    "Vel.MachNumber",
    "Vel.OrbitVelocity",
    "Vel.SurfaceVelocity",
    "Vel.VerticalSurfaceVelocity",
]

_Query1 = Literal[
    "ActivationGroup",
    "Craft.Altitude",
    "Craft.Apoapsis",
    "Craft.ApoapsisTime",
    "Craft.BoundMax",
    "Craft.BoundMin",
    "Craft.Destroyed",
    "Craft.Eccentricity",
    "Craft.Grounded",
    "Craft.IDToName",
    "Craft.Inclination",
    "Craft.IsPlayer",
    "Craft.Mass",
    "Craft.MeanAnomaly",
    "Craft.MeanMotion",
    "Craft.PartCount",
    "Craft.Periapsis",
    "Craft.PeriapsisArgument",
    "Craft.PeriapsisTime",
    "Craft.Period",
    "Craft.Planet",
    "Craft.Position",
    "Craft.RightAscension",
    "Craft.SemiMajorAxis",
    "Craft.SemiMinorAxis",
    "Craft.TrueAnomaly",
    "Craft.Velocity",
    "Part.Activated",
    "Part.Drag",
    "Part.DryMass",
    "Part.IDToName",
    "Part.Mass",
    "Part.MaxID",
    "Part.MinID",
    "Part.NameToID",
    "Part.PartType",
    "Part.Position",
    "Part.Temperature",
    "Part.ThisID",
    "Part.UnderWater",
    "Part.WetMass",
    "Planet.apoapsis",
    "Planet.apoapsistime",
    "Planet.atmosphereComposition",
    "Planet.atmosphereDensity",
    "Planet.atmosphereElements",
    "Planet.atmosphereHeight",
    "Planet.atmosphereScale",
    "Planet.childPlanets",
    "Planet.craftids",
    "Planet.crafts",
    "Planet.day",
    "Planet.eccentricity",
    "Planet.hasTerrain",
    "Planet.hydrosphereDensity",
    "Planet.hydrosphereElement",
    "Planet.inclination",
    "Planet.mass",
    "Planet.meananomaly",
    "Planet.meanmotion",
    "Planet.parent",
    "Planet.periapsis",
    "Planet.periapsisargument",
    "Planet.periapsistime",
    "Planet.period",
    "Planet.radius",
    "Planet.rightascension",
    "Planet.semimajoraxis",
    "Planet.semiminoraxis",
    "Planet.soiradius",
    "Planet.solarPosition",
    "Planet.structures",
    "Planet.toLatLongAgl",
    "Planet.toLatLongAsl",
    "Planet.toPosition",
    "Planet.toPositionOverSea",
    "Planet.trueanomaly",
    "Planet.velocity",
    "Planet.year",
    "Terrain.Color",
    "Terrain.Height",
]

_Query2 = Literal[
    "Part.LocalToPci",
    "Part.PciToLocal",
    "Raycast",
]

class _AltitudeProperties:
    agl: float
    asl: float

class _AtmosphereProperties:
    air_density: Any
    air_pressure: Any
    composition: Any
    elements: Any
    speed_of_sound: Any
    temperature: Any

class _FuelProperties:
    all_stages: Any
    battery: Any
    fuel_in_stage: Any
    mono: Any

class _InputProperties:
    brake: Any
    pitch: Any
    roll: Any
    slider1: Any
    slider2: Any
    slider3: Any
    slider4: Any
    throttle: float
    translate_forward: Any
    translate_right: Any
    translate_up: Any
    translation_mode: Any
    yaw: Any

class _MiscProperties:
    camera_pointing: Any
    camera_position: Any
    camera_up: Any
    grounded: Any
    num_stages: Any
    pid_pitch: Any
    pid_roll: Any
    solar_radiation: Any
    stage: Any

class _NameProperties:
    craft: Any

class _NavProperties:
    angle_of_attack: Any
    autopilot_pitch: Any
    bank_angle: Any
    craft_direction: Any
    craft_heading: Any
    craft_right: Any
    craft_up: Any
    east: Any
    north: Any
    pitch: Any
    position: Any
    side_slip: Any

class _OrbitProperties:
    apoapsis: Any
    eccentricity: Any
    inclination: Any
    periapsis: Any
    period: Any
    planet: str
    time_to_apoapsis: Any
    time_to_periapsis: Any

class _PerformanceProperties:
    mass: float
    max_active_engine_thrust: Any

class _TargetProperties:
    name: Any
    planet: Any
    position: Any
    velocity: Any

class _TimeProperties:
    frame_delta_time: float
    real_time: float
    time_since_launch: float
    total_time: float
    warp_amount: float

class _VelProperties:
    acceleration: Any
    angular_velocity: Any
    drag: Any
    gravity: Any
    lateral_surface_velocity: Any
    mach_number: Any
    orbit_velocity: Any
    surface_velocity: Any
    vertical_surface_velocity: float


class _Game:
    altitude: _AltitudeProperties
    atmosphere: _AtmosphereProperties
    fuel: _FuelProperties
    input: _InputProperties
    misc: _MiscProperties
    name: _NameProperties
    nav: _NavProperties
    orbit: _OrbitProperties
    performance: _PerformanceProperties
    target: _TargetProperties
    time: _TimeProperties
    vel: _VelProperties

    time_since_launch: float
    total_time: float
    frame_delta_time: float
    altitude_agl: float
    altitude_asl: float
    surface_velocity: Any
    orbit_velocity: Any
    vertical_velocity: float
    mass: float
    throttle: float
    planet: str

    def exp(self, x: float, /) -> float:
        """Return e raised to x."""
        ...
    def vector(self, x: float, y: float, z: float, /) -> Any: ...
    def x(self, vector: Any, /) -> float: ...
    def y(self, vector: Any, /) -> float: ...
    def z(self, vector: Any, /) -> float: ...
    def dot(self, left: Any, right: Any, /) -> float: ...
    @overload
    def read(self, name: _Query0, /) -> Any: ...
    @overload
    def read(self, name: _Query1, input1: Any, /) -> Any: ...
    @overload
    def read(self, name: _Query2, input1: Any, input2: Any, /) -> Any: ...

game: _Game


# Query namespaces mirror PYTHON_QUERY_NAMES in queries.py.
class _AltitudeQueries:
    AGL: float
    ASL: float

class _AtmosphereQueries:
    AirDensity: Any
    AirPressure: Any
    Composition: Any
    Elements: Any
    SpeedOfSound: Any
    Temperature: Any

class _CraftQueries:
    def Altitude(self, craft: Any, /) -> Any: ...
    def Apoapsis(self, craft: Any, /) -> Any: ...
    def ApoapsisTime(self, craft: Any, /) -> Any: ...
    def BoundMax(self, craft: Any, /) -> Any: ...
    def BoundMin(self, craft: Any, /) -> Any: ...
    def Destroyed(self, craft: Any, /) -> Any: ...
    def Eccentricity(self, craft: Any, /) -> Any: ...
    def Grounded(self, craft: Any, /) -> Any: ...
    def IDToName(self, craft_id: Any, /) -> Any: ...
    def Inclination(self, craft: Any, /) -> Any: ...
    def IsPlayer(self, craft: Any, /) -> Any: ...
    def Mass(self, craft: Any, /) -> Any: ...
    def MeanAnomaly(self, craft: Any, /) -> Any: ...
    def MeanMotion(self, craft: Any, /) -> Any: ...
    def PartCount(self, craft: Any, /) -> Any: ...
    def Periapsis(self, craft: Any, /) -> Any: ...
    def PeriapsisArgument(self, craft: Any, /) -> Any: ...
    def PeriapsisTime(self, craft: Any, /) -> Any: ...
    def Period(self, craft: Any, /) -> Any: ...
    def Planet(self, craft: Any, /) -> Any: ...
    def Position(self, craft: Any, /) -> Any: ...
    def RightAscension(self, craft: Any, /) -> Any: ...
    def SemiMajorAxis(self, craft: Any, /) -> Any: ...
    def SemiMinorAxis(self, craft: Any, /) -> Any: ...
    def TrueAnomaly(self, craft: Any, /) -> Any: ...
    def Velocity(self, craft: Any, /) -> Any: ...

class _FuelQueries:
    AllStages: Any
    Battery: Any
    FuelInStage: Any
    Mono: Any

class _InputQueries:
    Brake: Any
    Pitch: Any
    Roll: Any
    Slider1: Any
    Slider2: Any
    Slider3: Any
    Slider4: Any
    Throttle: float
    TranslateForward: Any
    TranslateRight: Any
    TranslateUp: Any
    TranslationMode: Any
    Yaw: Any

class _MiscQueries:
    CameraPointing: Any
    CameraPosition: Any
    CameraUp: Any
    Grounded: Any
    NumStages: Any
    PidPitch: Any
    PidRoll: Any
    SolarRadiation: Any
    Stage: Any

class _NameQueries:
    Craft: Any

class _NavQueries:
    AngleOfAttack: Any
    AutopilotPitch: Any
    BankAngle: Any
    CraftDirection: Any
    CraftHeading: Any
    CraftRight: Any
    CraftUp: Any
    East: Any
    North: Any
    Pitch: Any
    Position: Any
    SideSlip: Any

class _OrbitQueries:
    Apoapsis: Any
    Eccentricity: Any
    Inclination: Any
    Periapsis: Any
    Period: Any
    Planet: str
    TimeToApoapsis: Any
    TimeToPeriapsis: Any

class _PartQueries:
    def Activated(self, part: Any, /) -> Any: ...
    def Drag(self, part: Any, /) -> Any: ...
    def DryMass(self, part: Any, /) -> Any: ...
    def IDToName(self, part_id: Any, /) -> Any: ...
    def LocalToPci(self, part: Any, vector: Any, /) -> Any: ...
    def Mass(self, part: Any, /) -> Any: ...
    def MaxID(self, part: Any, /) -> Any: ...
    def MinID(self, part: Any, /) -> Any: ...
    def NameToID(self, part_name: Any, /) -> Any: ...
    def PartType(self, part: Any, /) -> Any: ...
    def PciToLocal(self, part: Any, vector: Any, /) -> Any: ...
    def Position(self, part: Any, /) -> Any: ...
    def Temperature(self, part: Any, /) -> Any: ...
    def ThisID(self, part: Any, /) -> Any: ...
    def UnderWater(self, part: Any, /) -> Any: ...
    def WetMass(self, part: Any, /) -> Any: ...

class _PerformanceQueries:
    Mass: float
    MaxActiveEngineThrust: Any

class _PlanetQueries:
    def apoapsis(self, planet: Any, /) -> Any: ...
    def apoapsistime(self, planet: Any, /) -> Any: ...
    def atmosphereComposition(self, planet: Any, /) -> Any: ...
    def atmosphereDensity(self, planet: Any, /) -> Any: ...
    def atmosphereElements(self, planet: Any, /) -> Any: ...
    def atmosphereHeight(self, planet: Any, /) -> Any: ...
    def atmosphereScale(self, planet: Any, /) -> Any: ...
    def childPlanets(self, planet: Any, /) -> Any: ...
    def craftids(self, planet: Any, /) -> Any: ...
    def crafts(self, planet: Any, /) -> Any: ...
    def day(self, planet: Any, /) -> Any: ...
    def eccentricity(self, planet: Any, /) -> Any: ...
    def hasTerrain(self, planet: Any, /) -> Any: ...
    def hydrosphereDensity(self, planet: Any, /) -> Any: ...
    def hydrosphereElement(self, planet: Any, /) -> Any: ...
    def inclination(self, planet: Any, /) -> Any: ...
    def mass(self, planet: Any, /) -> Any: ...
    def meananomaly(self, planet: Any, /) -> Any: ...
    def meanmotion(self, planet: Any, /) -> Any: ...
    def parent(self, planet: Any, /) -> Any: ...
    def periapsis(self, planet: Any, /) -> Any: ...
    def periapsisargument(self, planet: Any, /) -> Any: ...
    def periapsistime(self, planet: Any, /) -> Any: ...
    def period(self, planet: Any, /) -> Any: ...
    def radius(self, planet: Any, /) -> Any: ...
    def rightascension(self, planet: Any, /) -> Any: ...
    def semimajoraxis(self, planet: Any, /) -> Any: ...
    def semiminoraxis(self, planet: Any, /) -> Any: ...
    def soiradius(self, planet: Any, /) -> Any: ...
    def solarPosition(self, planet: Any, /) -> Any: ...
    def structures(self, planet: Any, /) -> Any: ...
    def toLatLongAgl(self, position: Any, /) -> Any: ...
    def toLatLongAsl(self, position: Any, /) -> Any: ...
    def toPosition(self, lat_long: Any, /) -> Any: ...
    def toPositionOverSea(self, lat_long: Any, /) -> Any: ...
    def trueanomaly(self, planet: Any, /) -> Any: ...
    def velocity(self, planet: Any, /) -> Any: ...
    def year(self, planet: Any, /) -> Any: ...

class _TargetQueries:
    Name: str
    Planet: str
    Position: Any
    Velocity: Any

class _TerrainQueries:
    def Color(self, position: Any, /) -> Any: ...
    def Height(self, position: Any, /) -> Any: ...

class _TimeQueries:
    FrameDeltaTime: float
    RealTime: float
    TimeSinceLaunch: float
    TotalTime: float
    WarpAmount: float

class _VelQueries:
    Acceleration: Any
    AngularVelocity: Any
    Drag: Any
    Gravity: Any
    LateralSurfaceVelocity: Any
    MachNumber: Any
    OrbitVelocity: Any
    SurfaceVelocity: Any
    VerticalVelocity: float


Altitude: _AltitudeQueries
Atmosphere: _AtmosphereQueries
Craft: _CraftQueries
Fuel: _FuelQueries
Input: _InputQueries
Misc: _MiscQueries
Name: _NameQueries
Nav: _NavQueries
Orbit: _OrbitQueries
Part: _PartQueries
Performance: _PerformanceQueries
Planet: _PlanetQueries
Target: _TargetQueries
Terrain: _TerrainQueries
Time: _TimeQueries
Vel: _VelQueries
