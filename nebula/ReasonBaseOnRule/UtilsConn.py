from nebula3.gclient.net import ConnectionPool
from nebula3.Config import Config as NebulaConfig
from nebula3.data import ResultSet

# -------------------- 参数 --------------------
OLD_SPACE       = "demo_basketballplayer"           # 已有业务数据空间
OLD_TAG         = "entity"           # 原业务 Tag
OLD_EDGE        = "rel"              # 原业务 Edge
NEBULA_ADDR     = ("127.0.0.1", 9669)
USER, PASSWD    = "root", "nebula"

# 0. 连接池
config = NebulaConfig()
pool = ConnectionPool()
pool.init([NEBULA_ADDR], config)

def session(space_name=None):
    """返回一个短生命周期 session"""
    s = pool.get_session(USER, PASSWD)

    if space_name is None:
        s.execute(f"USE {OLD_SPACE}")
    else:
        s.execute(f"USE {space_name}")
    return s