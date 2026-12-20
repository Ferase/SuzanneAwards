"""
Registry of all daily achievements that could be randomly picked on a new day.
"""



from .._base import DailyAchievement

# General
from .do_operations import DoOperations
from .select_objects import SelectObjects

# Object Creation
from .create_meshes import CreateMeshes
from .create_armatures import CreateArmatures
from .create_curves import CreateCurves
from .create_lights import CreateLights
from .create_materials import CreateMaterials
from .create_cameras import CreateCameras
from .create_images import CreateImages

# Object Editing
from .create_bones import CreateBones
from .create_modifiers import CreateModifiers
from .create_shapekeys import CreateShapeKeys
from .create_uvunwrap import CreateUVUnwrap
from .convert_objects import ConvertObjects
from .move_football import MoveFootballFields
from .rotate_circles import RotateCircles
from .create_faces import CreateFaces
from .create_edges import CreateEdges
from .create_loopcuts import CreateLoopCuts
from .merge_distance import MergeDistance
from .delete_faces import DeleteFaces
from .delete_edges import DeleteEdges
from .delete_vertices import DeleteVertices
from .mesh_inset import MeshInset
from .mesh_spin import MeshSpin
from .mesh_bevel import MeshBevel
from .mesh_knife import MeshKnife
from .edit_uv_mesh import EditUVMesh

# Nodes
from .create_nodes_compositor import CreateNodesCompositor
from .create_nodes_geometry import CreateNodesGeometry
from .create_nodes_shader import CreateNodesShader
from .create_geometrynodes import CreateGeometryNodes

# Rebder
from .render_images import RenderImages
from .render_animations import RenderAnimations
from .render_frames import RenderFrames
from .render_50p import Render50P
from .render_engine_eevee import RenderEngineEevee
from .render_engine_cycles import RenderEngineCycles
from .render_composite import RenderComposite
from .render_time import RenderTime

# Animation
from .keyframe_interp import KeyframeInterp
from .create_fcurvemodifiers import CreateFCurveModifiers
from .move_graph import MoveGraph

# Project
from .save_projects import SaveProjects
from .save_projectcopies import SaveProjectCopies
from .open_projects import OpenProjects
from .import_projects import ImportProjects

# Usage Time
from .time_used import TimeUsed



# Consistent achievements that always appear
DAILY_ACHIEVEMENT_CLASSES_CONSISTENT: list[DailyAchievement] = [
    # General
    DoOperations,

    # Usage Time
    TimeUsed
]

# Achievements that have a random chance of appearing
DAILY_ACHIEVEMENT_CLASSES_RNG: list[DailyAchievement] = [
    # General
    SelectObjects,

    # Object Creation
    CreateMeshes,
    CreateArmatures,
    CreateCurves,
    CreateLights,
    CreateMaterials,
    CreateCameras,
    CreateImages,

    # Object Editing
    CreateBones,
    CreateModifiers,
    CreateShapeKeys,
    CreateUVUnwrap,
    ConvertObjects,
    MoveFootballFields,
    RotateCircles,
    CreateFaces,
    CreateEdges,
    CreateLoopCuts,
    MergeDistance,
    DeleteFaces,
    DeleteEdges,
    DeleteVertices,
    MeshInset,
    MeshSpin,
    MeshBevel,
    MeshKnife,
    EditUVMesh,

    # Nodes
    CreateNodesCompositor,
    CreateNodesGeometry,
    CreateNodesShader,
    CreateGeometryNodes,

    # Animation
    KeyframeInterp,
    CreateFCurveModifiers,
    MoveGraph,

    # Render
    RenderImages,
    RenderAnimations,
    RenderFrames,
    Render50P,
    RenderEngineEevee,
    RenderEngineCycles,
    RenderComposite,
    RenderTime,

    # Project
    SaveProjects,
    SaveProjectCopies,
    OpenProjects,
    ImportProjects
]
