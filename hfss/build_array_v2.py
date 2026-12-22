# -*- coding: utf-8 -*-
# HFSS / AEDT IronPython script
# Builds a fully parametric 1x8 series-fed microstrip patch array at 77 GHz.
# Run inside Ansys Electronics Desktop: Tools > Run Script.

import ScriptEnv

ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

PROJECT_NAME = "HFSS_77GHz_1x8_SeriesFed_Parametric"
DESIGN_NAME  = "Design_1x8_77GHz"

RUN_ANALYSIS = True
NUM_ELEMS = 8

# --------------------------------------------------------------------------
# New project and HFSS design
# --------------------------------------------------------------------------
oProject = oDesktop.NewProject()
if oProject is None:
    oProject = oDesktop.GetActiveProject()

try:
    oProject.Rename(PROJECT_NAME, True)
except:
    pass

oProject.InsertDesign("HFSS", DESIGN_NAME, "DrivenModal", "")
oDesign = oProject.SetActiveDesign(DESIGN_NAME)
oEditor = oDesign.SetActiveEditor("3D Modeler")

oEditor.SetModelUnits(
    [
        "NAME:Units Parameter",
        "Units:=", "mm",
        "Rescale:=", False
    ]
)

# --------------------------------------------------------------------------
# Design variables
# --------------------------------------------------------------------------
variables = [
    ("f0", "77GHz"),
    ("f_start", "70GHz"),
    ("f_stop", "85GHz"),

    ("er_sub", "2.2"),
    ("tand_sub", "0.0009"),
    ("h_sub", "0.127mm"),

    ("lambda0", "3.896mm"),
    ("eps_eff", "2.025"),

    ("W_patch", "1.540mm"),
    ("L_patch", "1.237mm"),
    ("W_feed", "0.392mm"),
    ("d_elem", "2.338mm"),

    # Inset gap parameters
    ("y_inset", "0.412mm"),   # Length of inset cut into each patch along X
    ("g_inset", "0.100mm"),   # Gap/notch width beside feed line along Y

    ("N_elem", "8"),
    ("N_sweep", "201"),
    ("Z_port", "50ohm"),

    ("z_top", "0mm"),
    ("z_gnd", "-h_sub"),
    ("x_ctr", "0mm"),
    ("y_ctr", "0mm"),

    ("feed_ext", "d_elem/2"),
    ("L_feed", "(N_elem-1)*d_elem + L_patch + 2*feed_ext"),
    ("x_feed_start", "-L_feed/2"),

    ("board_margin_x", "2mm"),
    ("board_margin_y", "2mm"),
    ("L_board", "L_feed + 2*board_margin_x"),
    ("W_board", "W_patch + 2*board_margin_y"),

    ("x_patch1", "-((N_elem-1)*d_elem + L_patch)/2"),
    ("x_board_start", "-L_board/2"),
    ("y_board_start", "-W_board/2"),

    ("air_clear", "2mm"),
    ("L_air", "L_board + 2*air_clear"),
    ("W_air", "W_board + 2*air_clear"),
    ("H_air", "h_sub + 2*air_clear"),
    ("x_air_start", "-L_air/2"),
    ("y_air_start", "-W_air/2"),
    ("z_air_start", "z_gnd - air_clear"),

    ("dY_dup", "0mm"),
    ("dZ_dup", "0mm")
]

new_props = ["NAME:NewProps"]
for item in variables:
    new_props.append(
        [
            "NAME:" + item[0],
            "PropType:=", "VariableProp",
            "UserDef:=", True,
            "Value:=", item[1]
        ]
    )

oDesign.ChangeProperty(
    [
        "NAME:AllTabs",
        [
            "NAME:LocalVariableTab",
            [
                "NAME:PropServers",
                "LocalVariables"
            ],
            new_props
        ]
    ]
)

# --------------------------------------------------------------------------
# Material: Rogers RO5880
# --------------------------------------------------------------------------
oDefinitionManager = oProject.GetDefinitionManager()

mat_ro5880 = [
    "NAME:RO5880_param",
    "CoordinateSystemType:=", "Cartesian",
    "BulkOrSurfaceType:=", 1,
    [
        "NAME:PhysicsTypes",
        "set:=", ["Electromagnetic"]
    ],
    "permittivity:=", "er_sub",
    "dielectric_loss_tangent:=", "tand_sub",
    "conductivity:=", "0",
    "magnetic_loss_tangent:=", "0"
]

try:
    oDefinitionManager.AddMaterial(mat_ro5880)
except:
    try:
        oDefinitionManager.EditMaterial("RO5880_param", mat_ro5880)
    except:
        pass

# --------------------------------------------------------------------------
# Helper functions
# --------------------------------------------------------------------------
def quoted_material(material_name):
    return '"' + material_name + '"'


def create_box(name, x, y, z, sx, sy, sz, material_name, transparency, color):
    oEditor.CreateBox(
        [
            "NAME:BoxParameters",
            "XPosition:=", x,
            "YPosition:=", y,
            "ZPosition:=", z,
            "XSize:=", sx,
            "YSize:=", sy,
            "ZSize:=", sz
        ],
        [
            "NAME:Attributes",
            "Name:=", name,
            "Flags:=", "",
            "Color:=", color,
            "Transparency:=", transparency,
            "PartCoordinateSystem:=", "Global",
            "UDMId:=", "",
            "MaterialValue:=", quoted_material(material_name),
            "SurfaceMaterialValue:=", "\"\"",
            "SolveInside:=", True,
            "IsMaterialEditable:=", True,
            "UseMaterialAppearance:=", False
        ]
    )


def create_rectangle(name, axis, x, y, z, width, height, material_name, transparency, color):
    oEditor.CreateRectangle(
        [
            "NAME:RectangleParameters",
            "IsCovered:=", True,
            "XStart:=", x,
            "YStart:=", y,
            "ZStart:=", z,
            "Width:=", width,
            "Height:=", height,
            "WhichAxis:=", axis
        ],
        [
            "NAME:Attributes",
            "Name:=", name,
            "Flags:=", "",
            "Color:=", color,
            "Transparency:=", transparency,
            "PartCoordinateSystem:=", "Global",
            "UDMId:=", "",
            "MaterialValue:=", quoted_material(material_name),
            "SurfaceMaterialValue:=", "\"\"",
            "SolveInside:=", True,
            "IsMaterialEditable:=", True,
            "UseMaterialAppearance:=", False
        ]
    )


def rename_object(old_name, new_name):
    oEditor.ChangeProperty(
        [
            "NAME:AllTabs",
            [
                "NAME:Geometry3DAttributeTab",
                [
                    "NAME:PropServers",
                    old_name
                ],
                [
                    "NAME:ChangedProps",
                    [
                        "NAME:Name",
                        "Value:=", new_name
                    ]
                ]
            ]
        ]
    )


def subtract_tools(blank_object, tool_objects, keep_originals=False):
    if isinstance(tool_objects, list):
        tool_string = ",".join(tool_objects)
    else:
        tool_string = tool_objects

    oEditor.Subtract(
        [
            "NAME:Selections",
            "Blank Parts:=", blank_object,
            "Tool Parts:=", tool_string
        ],
        [
            "NAME:SubtractParameters",
            "KeepOriginals:=", keep_originals
        ]
    )

# --------------------------------------------------------------------------
# Geometry
# X = array axis, Y = patch width direction, Z = vertical direction.
# --------------------------------------------------------------------------

# Ground sheet
create_rectangle(
    "GND_Sheet",
    "Z",
    "x_board_start",
    "y_board_start",
    "z_gnd",
    "L_board",
    "W_board",
    "vacuum",
    0.4,
    "(120 120 120)"
)

# Substrate
create_box(
    "Substrate",
    "x_board_start",
    "y_board_start",
    "z_gnd",
    "L_board",
    "W_board",
    "h_sub",
    "RO5880_param",
    0.55,
    "(0 180 0)"
)

# Feedline sheet
create_rectangle(
    "FeedLine",
    "Z",
    "x_feed_start",
    "-W_feed/2",
    "z_top",
    "L_feed",
    "W_feed",
    "vacuum",
    0.0,
    "(255 170 0)"
)

# --------------------------------------------------------------------------
# Patches with parametric inset gaps
# Each patch gets two cut rectangles:
#   upper gap: Y = W_feed/2 to W_feed/2 + g_inset
#   lower gap: Y = -W_feed/2 - g_inset to -W_feed/2
# Gap length along X = y_inset
# --------------------------------------------------------------------------
patch_names = []

for i in range(NUM_ELEMS):
    patch_name = "Patch_%d" % (i + 1)
    patch_names.append(patch_name)

    if i == 0:
        x_position = "x_patch1"
    else:
        x_position = "x_patch1+%d*d_elem" % i

    create_rectangle(
        patch_name,
        "Z",
        x_position,
        "-W_patch/2",
        "z_top",
        "L_patch",
        "W_patch",
        "vacuum",
        0.0,
        "(255 170 0)"
    )

    gap_top = "Gap_Top_%d" % (i + 1)
    create_rectangle(
        gap_top,
        "Z",
        x_position,
        "W_feed/2",
        "z_top",
        "y_inset",
        "g_inset",
        "vacuum",
        0.8,
        "(255 0 0)"
    )

    gap_bottom = "Gap_Bottom_%d" % (i + 1)
    create_rectangle(
        gap_bottom,
        "Z",
        x_position,
        "-W_feed/2-g_inset",
        "z_top",
        "y_inset",
        "g_inset",
        "vacuum",
        0.8,
        "(255 0 0)"
    )

    subtract_tools(
        patch_name,
        [gap_top, gap_bottom],
        keep_originals=False
    )

# Unite feedline and patches into one single sheet
top_objects = ["FeedLine"] + patch_names
oEditor.Unite(
    [
        "NAME:Selections",
        "Selections:=", ",".join(top_objects)
    ],
    [
        "NAME:UniteParameters",
        "KeepOriginals:=", False
    ]
)

rename_object("FeedLine", "RadiatingLayer")

# --------------------------------------------------------------------------
# Boundaries
# --------------------------------------------------------------------------
oBoundary = oDesign.GetModule("BoundarySetup")

oBoundary.AssignPerfectE(
    [
        "NAME:PEC_Top",
        "Objects:=", ["RadiatingLayer"],
        "InfGroundPlane:=", False
    ]
)

oBoundary.AssignPerfectE(
    [
        "NAME:PEC_Ground",
        "Objects:=", ["GND_Sheet"],
        "InfGroundPlane:=", False
    ]
)

# --------------------------------------------------------------------------
# Lumped port
# --------------------------------------------------------------------------
create_rectangle(
    "LumpedPort_Sheet",
    "X",
    "x_feed_start",
    "-W_feed/2",
    "z_gnd",
    "W_feed",
    "h_sub",
    "vacuum",
    0.2,
    "(0 120 255)"
)

oBoundary.AssignLumpedPort(
    [
        "NAME:Port1",
        "Objects:=", ["LumpedPort_Sheet"],
        "RenormalizeAllTerminals:=", True,
        "DoDeembed:=", False,
        [
            "NAME:Modes",
            [
                "NAME:Mode1",
                "ModeNum:=", 1,
                "UseIntLine:=", True,
                [
                    "NAME:IntLine",
                    "Start:=", ["x_feed_start", "y_ctr", "z_gnd"],
                    "End:=",   ["x_feed_start", "y_ctr", "z_top"]
                ],
                "AlignmentGroup:=", 0,
                "CharImp:=", "Zpi",
                "RenormImp:=", "Z_port"
            ]
        ],
        "ShowReporterFilter:=", False,
        "ReporterFilter:=", [True]
    ]
)

# --------------------------------------------------------------------------
# Airbox and radiation boundary
# --------------------------------------------------------------------------
create_box(
    "AirBox",
    "x_air_start",
    "y_air_start",
    "z_air_start",
    "L_air",
    "W_air",
    "H_air",
    "vacuum",
    0.85,
    "(160 220 255)"
)

oBoundary.AssignRadiation(
    [
        "NAME:Rad_Airbox",
        "Objects:=", ["AirBox"],
        "IsIncidentField:=", False,
        "IsEnforcedField:=", False,
        "IsFssReference:=", False,
        "IsForPML:=", False
    ]
)

# --------------------------------------------------------------------------
# Far-field sphere setup
# --------------------------------------------------------------------------
try:
    oRadField = oDesign.GetModule("RadField")
    oRadField.InsertFarFieldSphereSetup(
        [
            "NAME:InfiniteSphere1",
            "UseCustomRadiationSurface:=", False,
            "ThetaStart:=", "-180deg",
            "ThetaStop:=", "180deg",
            "ThetaStep:=", "1deg",
            "PhiStart:=", "-180deg",
            "PhiStop:=", "180deg",
            "PhiStep:=", "1deg",
            "UseLocalCS:=", False
        ]
    )
except:
    pass

# --------------------------------------------------------------------------
# Simulation setup and sweep
# --------------------------------------------------------------------------
oAnalysis = oDesign.GetModule("AnalysisSetup")

oAnalysis.InsertSetup(
    "HfssDriven",
    [
        "NAME:Setup_77GHz",
        "IsEnabled:=", True,
        "Frequency:=", "f0",
        "MaxDeltaS:=", 0.01,
        "MaximumPasses:=", 15,
        "MinimumPasses:=", 3,
        "MinimumConvergedPasses:=", 2,
        "PercentRefinement:=", 30,
        "BasisOrder:=", 1,
        "DoLambdaRefine:=", True,
        "DoMaterialLambda:=", True,
        "SetLambdaTarget:=", False,
        "UseMaxTetIncrease:=", False,
        "PortAccuracy:=", 2,
        "UseABCOnPort:=", False,
        "SetPortMinMaxTri:=", False,
        "UseDomains:=", False,
        "UseIterativeSolver:=", False,
        "SaveRadFieldsOnly:=", False,
        "SaveAnyFields:=", True,
        "IESolverType:=", "Auto"
    ]
)

oAnalysis.InsertFrequencySweep(
    "Setup_77GHz",
    [
        "NAME:Sweep_70_85GHz",
        "IsEnabled:=", True,
        "RangeType:=", "LinearCount",
        "RangeStart:=", "f_start",
        "RangeEnd:=", "f_stop",
        "RangeCount:=", "N_sweep",
        "Type:=", "Interpolating",
        "SaveFields:=", True,
        "SaveRadFields:=", True,
        "InterpTolerance:=", 0.5,
        "InterpMaxSolns:=", 250,
        "InterpMinSolns:=", 0,
        "InterpMinSubranges:=", 1,
        "ExtrapToDC:=", False
    ]
)

# Fit view and validate
try:
    oEditor.FitAll()
except:
    pass

try:
    oDesign.ValidateDesign()
except:
    pass

try:
    oDesktop.AddMessage(oProject.GetName(), DESIGN_NAME, 0, "77 GHz 1x8 parametric HFSS model with inset gaps created.")
except:
    pass

if RUN_ANALYSIS:
    try:
        oDesktop.AddMessage(oProject.GetName(), DESIGN_NAME, 0, "Starting HFSS analysis: Setup_77GHz.")
    except:
        pass

    try:
        oDesign.Analyze("Setup_77GHz")
    except:
        oDesign.AnalyzeAll()