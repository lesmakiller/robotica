import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/lesmakiller-u/robotica/bodega_ws/src/bodega_nav/install/bodega_nav'
