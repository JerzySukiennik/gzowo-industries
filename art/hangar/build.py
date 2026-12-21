"""Author and export the complete hangar in Blender's background process."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fabrication as fab
import architecture
import bench
import garage
import archive
import machinery

fab.reset()
architecture.build()
bench.build()
garage.build()
archive.build()
machinery.build()


def mounts(root):
    archive.mount_sockets(root)
    garage.mount_vehicle(root)


fab.finish(mounts)
