# logic_4_20.py
# 说明（与YAML内函数名保持一致）：
# - gen_capacities: 生成容量列表，指定索引处容量为2，其余为1
# - choose_critical: 选择关键服务集合（按字典序前 critical_num 个）
# - get_non_critical: 给定服务列表与关键集合，返回非关键集合
# - extract_mapping: 返回服务->服务器的部署映射的无引号字符串格式，如[(S1,A1),(S2,B1)]
# - extract_counts: 返回各服务器承载的服务数量的无引号字符串格式，如[1,2,1]
# - extract_two_server_name: 返回容量为2的服务器名称字符串，如A1
# - services_on_two_server: 返回容量为2服务器上的服务列表的无引号字符串格式，如[S1,S2]
# 注意：extract_mapping/extract_counts/服务集合函数需要在YAML环境中传入get_value以读取模型取值

def gen_capacities(server_num, two_server_index, service_num):
    """
    生成服务器容量列表：
    - 长度为 server_num
    - two_server_index 位置容量为 2，其余位置容量为 1
    """
    if not isinstance(server_num, int) or not isinstance(two_server_index, int) or not isinstance(service_num, int):
        raise ValueError('gen_capacities inputs must be integers')
    if server_num < 3:
        raise ValueError('server_num must be at least 3')
    if not (0 <= two_server_index < server_num):
        raise ValueError('two_server_index out of range')
    caps = [1 for _ in range(server_num)]
    caps[two_server_index] = 2
    return caps

def choose_critical(services, critical_num):
    """
    从 services 中选出关键服务集合：
    - 选取按字典序前 critical_num 个服务，保证稳定性和可解释性
    """
    if not isinstance(critical_num, int) or critical_num < 1:
        raise ValueError('critical_num must be positive int')
    if critical_num > len(services):
        raise ValueError('critical_num cannot exceed number of services')
    return list(services[:critical_num])

def get_non_critical(services, critical_services):
    """
    返回非关键服务集合（按原序保持稳定）
    """
    cs = set(critical_services)
    return [s for s in services if s not in cs]

def extract_mapping(services, servers, assign, solutions, get_value):
    """
    提取唯一解下的服务到服务器的映射，并以无引号字符串格式返回：
    形如[(S1,A1),(S2,B1),...]
    """
    if not solutions:
        return '[]'
    sol = solutions[0]
    pairs = []
    for s in services:
        mapped_srv = None
        for srv in servers:
            if get_value(sol, assign[(s, srv)]):
                mapped_srv = srv
                break
        if mapped_srv is None:
            raise ValueError('inconsistent solution: service has no server')
        # 无引号格式
        pairs.append(f'({s},{mapped_srv})')
    return '[' + ','.join(pairs) + ']'

def extract_counts(services, servers, assign, solutions, get_value):
    """
    提取唯一解下每台服务器承载的服务数量，并以无引号字符串格式返回：
    形如[1,2,1,...]
    """
    if not solutions:
        return '[]'
    sol = solutions[0]
    nums = []
    for srv in servers:
        c = 0
        for s in services:
            if get_value(sol, assign[(s, srv)]):
                c += 1
        nums.append(str(c))
    return '[' + ','.join(nums) + ']'

def extract_two_server_name(servers, two_server_index):
    """
    返回容量为2的服务器名称（无引号字符串）
    """
    if not (0 <= two_server_index < len(servers)):
        raise ValueError('two_server_index out of range')
    return servers[two_server_index]

def services_on_two_server(services, servers, assign, solutions, get_value, two_server_index):
    """
    返回容量为2服务器上的服务列表（按字典序输出），无引号字符串格式：
    形如[S1,S2,...]
    """
    if not solutions:
        return '[]'
    sol = solutions[0]
    srv = servers[two_server_index]
    res = []
    for s in services:
        if get_value(sol, assign[(s, srv)]):
            res.append(s)
    res.sort()
    return '[' + ','.join(res) + ']'