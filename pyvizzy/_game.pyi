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

class _Game:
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
