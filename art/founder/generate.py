"""Generate shape and material data for Blender."""
import argparse
from anatomy import *
import detail

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument('variant',choices=['A','B'])
    parser.add_argument('--skip-fibres',action='store_true')
    parser.add_argument('--reuse-maps',action='store_true')
    args=parser.parse_args()
    v=Founder(args.variant)
    if not args.reuse_maps or not (CACHE/f'pores{args.variant}.png').exists():
        detail.surfaces(args.variant)
    detail.eyes(v)
    detail.mouth(v)
    if not args.skip_fibres:
        import fibres
        fibres.groom(v)
    v.save()
