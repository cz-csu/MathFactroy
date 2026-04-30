# logic_17_5.py
import random

# Global cache to ensure consistent scenario across multiple variable formulas
_SCENARIO_CACHE = {}

def pick_method_label(methods_labels, site_num):
    """
    Pick a feasible target method label given the site_num.
    Feasibility:
      A 求同法: site_num >= 3
      B 求异法: site_num >= 2
      C 并进法: site_num >= 3
      D 共变法: site_num >= 4 (needs graded adopters and >=1 non adopter)
      E 剩余法: site_num >= 3
    """
    feasible = []
    for lbl in methods_labels:
        if lbl == 'A' and site_num >= 3:
            feasible.append(lbl)
        elif lbl == 'B' and site_num >= 2:
            feasible.append(lbl)
        elif lbl == 'C' and site_num >= 3:
            feasible.append(lbl)
        elif lbl == 'D' and site_num >= 4:
            feasible.append(lbl)
        elif lbl == 'E' and site_num >= 3:
            feasible.append(lbl)
    if not feasible:
        feasible = ['B']
    # Slight random skew to diversify distribution
    weights = {'A': 3, 'B': 2, 'C': 3, 'D': 2, 'E': 2}
    pool = []
    for f in feasible:
        pool.extend([f] * weights.get(f, 1))
    return random.choice(pool)

# ---------- Scenario builders (canonical evidence sets for A..E) ----------

def _build_A(site_num):
    # Agreement: effect present with factor across varied contexts; absent/high where factor absent.
    adopters_min = max(2, site_num // 2)
    adopters_max = max(adopters_min, site_num - 1)
    adopters_count = random.randint(adopters_min, adopters_max)
    non_adopters_count = site_num - adopters_count
    if non_adopters_count < 1:
        adopters_count = site_num - 1
        non_adopters_count = 1
    conf_list = random.sample(
        ['温度', '湿度', '班次', '润滑剂类型', '原料批次', '操作经验'], random.randint(2, 4)
    )
    scenario = {
        'adopters_count': adopters_count,
        'non_adopters_count': non_adopters_count,
        'confounders_varied': True,
        'confounders_constant': False,
        'effect_reduction_in_adopters': True,
        'effect_high_in_non_adopters': True,
        'matched_pair': False,
        'pair_count': 0,
        'dosage_levels': [],
        'effects_by_level': [],
        'dosage_monotonic': False,
        'unique_common_cause': True,
        'residual_flag': False,
        'known_interventions_present': False,
        'known_effects_accounted': False,
        'confounders_list': conf_list
    }
    return scenario

def _build_B(site_num):
    # Difference: matched pair(s) identical except adoption; effect differs accordingly.
    adopters_count = 1
    non_adopters_count = max(1, site_num - adopters_count)
    pair_count = random.randint(1, min(2, non_adopters_count))
    scenario = {
        'adopters_count': adopters_count,
        'non_adopters_count': non_adopters_count,
        'confounders_varied': False,
        'confounders_constant': True,
        'effect_reduction_in_adopters': True,
        'effect_high_in_non_adopters': True,
        'matched_pair': True,
        'pair_count': pair_count,
        'dosage_levels': [],
        'effects_by_level': [],
        'dosage_monotonic': False,
        'unique_common_cause': False,
        'residual_flag': False,
        'known_interventions_present': False,
        'known_effects_accounted': False,
        'confounders_list': ['温度', '湿度', '班次', '润滑剂类型']  # 标明一致
    }
    return scenario

def _build_C(site_num):
    # Joint method: agreement across varied contexts + at least one matched pair indicating pure difference.
    adopters_min = max(2, site_num // 2)
    adopters_max = max(adopters_min, site_num - 1)
    adopters_count = random.randint(adopters_min, adopters_max)
    non_adopters_count = site_num - adopters_count
    if non_adopters_count < 1:
        adopters_count = site_num - 1
        non_adopters_count = 1
    pair_count = random.randint(1, min(2, non_adopters_count))
    conf_list = random.sample(
        ['温度', '湿度', '班次', '润滑剂类型', '原料批次', '操作经验'], random.randint(2, 4)
    )
    scenario = {
        'adopters_count': adopters_count,
        'non_adopters_count': non_adopters_count,
        'confounders_varied': True,
        'confounders_constant': False,
        'effect_reduction_in_adopters': True,
        'effect_high_in_non_adopters': True,
        'matched_pair': True,
        'pair_count': pair_count,
        'dosage_levels': [],
        'effects_by_level': [],
        'dosage_monotonic': False,
        'unique_common_cause': True,
        'residual_flag': False,
        'known_interventions_present': False,
        'known_effects_accounted': False,
        'confounders_list': conf_list
    }
    return scenario

def _strict_monotonic(effects):
    return (isinstance(effects, list) and len(effects) >= 3 and
            all(effects[i] < effects[i+1] for i in range(len(effects)-1)))

def _build_D(site_num):
    # Concomitant variation: graded adoption intensity correlates with graded effect.
    max_adopters = site_num - 1
    min_adopters = 3
    adopters_count = random.randint(min_adopters, max_adopters)
    non_adopters_count = site_num - adopters_count
    # Construct monotonic dosage levels (precision grades 2..9, up to 6 bins)
    k = adopters_count
    base_levels = sorted(random.sample(range(2, 10), min(k, random.choice([3, 4, 5, 6]))))
    adopters_count = len(base_levels)
    non_adopters_count = max(1, site_num - adopters_count)
    # Monotonic effect vector aligned with dosage levels (higher level -> larger reduction)
    base_effects = []
    start = random.randint(10, 20)  # 起始降幅百分位
    step = random.randint(3, 7)     # 递增幅度
    for i in range(len(base_levels)):
        base_effects.append(start + step * i)
    if not _strict_monotonic(base_effects):
        base_effects = sorted(base_effects)
    scenario = {
        'adopters_count': adopters_count,
        'non_adopters_count': non_adopters_count,
        'confounders_varied': False,
        'confounders_constant': True,
        'effect_reduction_in_adopters': True,
        'effect_high_in_non_adopters': True,
        'matched_pair': False,
        'pair_count': 0,
        'dosage_levels': base_levels,
        'effects_by_level': base_effects,
        'dosage_monotonic': True,
        'unique_common_cause': False,
        'residual_flag': False,
        'known_interventions_present': False,
        'known_effects_accounted': False,
        'confounders_list': ['温度', '湿度', '班次', '润滑剂类型']  # 标明一致
    }
    return scenario

def _build_E(site_num):
    # Residues: known interventions explain part of effect; residual stably appears with the new factor.
    adopters_min = max(1, site_num // 3)
    adopters_max = max(adopters_min, site_num - 1)
    adopters_count = random.randint(adopters_min, adopters_max)
    non_adopters_count = site_num - adopters_count
    if non_adopters_count < 1:
        adopters_count = site_num - 1
        non_adopters_count = 1
    known_measures = random.sample(
        ['更换原料', '优化班次', '改进润滑剂', '加强培训'], random.randint(2, 3)
    )
    scenario = {
        'adopters_count': adopters_count,
        'non_adopters_count': non_adopters_count,
        'confounders_varied': True,
        'confounders_constant': False,
        'effect_reduction_in_adopters': True,
        'effect_high_in_non_adopters': True,
        'matched_pair': False,
        'pair_count': 0,
        'dosage_levels': [],
        'effects_by_level': [],
        'dosage_monotonic': False,
        'unique_common_cause': False,
        'residual_flag': True,
        'known_interventions_present': True,
        'known_effects_accounted': True,
        'confounders_list': known_measures
    }
    return scenario

def _compatible_A(sc):
    return (sc['confounders_varied'] and
            sc['effect_reduction_in_adopters'] and
            sc['effect_high_in_non_adopters'] and
            sc['unique_common_cause'] and
            not sc['matched_pair'] and
            not sc['dosage_monotonic'])

def _compatible_B(sc):
    return (sc['confounders_constant'] and
            sc['adopters_count'] == 1 and
            sc['effect_reduction_in_adopters'] and
            sc['effect_high_in_non_adopters'] and
            sc['matched_pair'] and
            not sc['dosage_monotonic'])

def _compatible_C(sc):
    return (sc['confounders_varied'] and
            sc['matched_pair'] and
            sc['effect_reduction_in_adopters'] and
            sc['effect_high_in_non_adopters'] and
            sc['unique_common_cause'] and
            not sc['dosage_monotonic'])

def _compatible_D(sc):
    return (sc['confounders_constant'] and
            sc['dosage_monotonic'] and
            isinstance(sc['dosage_levels'], list) and
            len(sc['dosage_levels']) >= 3 and
            isinstance(sc['effects_by_level'], list) and
            len(sc['effects_by_level']) == len(sc['dosage_levels']) and
            _strict_monotonic(sc['effects_by_level']) and
            sc['effect_reduction_in_adopters'] and
            sc['effect_high_in_non_adopters'] and
            not sc['matched_pair'])

def _compatible_E(sc):
    return (sc['residual_flag'] and
            sc['known_interventions_present'] and
            sc['known_effects_accounted'] and
            not sc['dosage_monotonic'] and
            not sc['unique_common_cause'])

def build_scenario(method_label, site_num):
    if method_label == 'A':
        return _build_A(site_num)
    if method_label == 'B':
        return _build_B(site_num)
    if method_label == 'C':
        return _build_C(site_num)
    if method_label == 'D':
        return _build_D(site_num)
    return _build_E(site_num)

def ensure_unique_scenario(method_label, site_num):
    """
    Build and, if necessary, minimally adjust scenario flags to ensure that exactly
    one method (the chosen label) is compatible. This reduces reliance on assertion failures.
    """
    sc = build_scenario(method_label, site_num)
    checks = {
        'A': _compatible_A(sc),
        'B': _compatible_B(sc),
        'C': _compatible_C(sc),
        'D': _compatible_D(sc),
        'E': _compatible_E(sc),
    }
    # If unique already, return as-is
    if sum(1 for k, v in checks.items() if v) == 1 and checks.get(method_label, False):
        return sc
    # Repair based on target label by enforcing key discriminators
    if method_label == 'A':
        sc['confounders_varied'] = True
        sc['confounders_constant'] = False
        sc['matched_pair'] = False
        sc['dosage_monotonic'] = False
        sc['unique_common_cause'] = True
        sc['residual_flag'] = False
        sc['known_interventions_present'] = False
        sc['known_effects_accounted'] = False
        sc['effects_by_level'] = []
        sc['dosage_levels'] = []
    elif method_label == 'B':
        sc['confounders_constant'] = True
        sc['confounders_varied'] = False
        sc['adopters_count'] = 1
        sc['matched_pair'] = True
        sc['dosage_monotonic'] = False
        sc['unique_common_cause'] = False
        sc['residual_flag'] = False
        sc['known_interventions_present'] = False
        sc['known_effects_accounted'] = False
        sc['effects_by_level'] = []
        sc['dosage_levels'] = []
    elif method_label == 'C':
        sc['confounders_varied'] = True
        sc['confounders_constant'] = False
        sc['matched_pair'] = True
        sc['unique_common_cause'] = True
        sc['dosage_monotonic'] = False
        sc['residual_flag'] = False
        sc['known_interventions_present'] = False
        sc['known_effects_accounted'] = False
        sc['effects_by_level'] = []
        sc['dosage_levels'] = []
    elif method_label == 'D':
        sc['confounders_constant'] = True
        sc['confounders_varied'] = False
        sc['matched_pair'] = False
        sc['dosage_monotonic'] = True
        if not sc.get('dosage_levels'):
            sc['dosage_levels'] = sorted(random.sample(range(2, 10), 3))
        if not sc.get('effects_by_level') or len(sc['effects_by_level']) != len(sc['dosage_levels']):
            start = random.randint(10, 20)
            step = random.randint(3, 7)
            sc['effects_by_level'] = [start + step * i for i in range(len(sc['dosage_levels']))]
        if not _strict_monotonic(sc['effects_by_level']):
            sc['effects_by_level'] = sorted(sc['effects_by_level'])
        sc['unique_common_cause'] = False
        sc['residual_flag'] = False
        sc['known_interventions_present'] = False
        sc['known_effects_accounted'] = False
    else:  # 'E'
        sc['confounders_varied'] = True
        sc['confounders_constant'] = False
        sc['matched_pair'] = False
        sc['dosage_monotonic'] = False
        sc['unique_common_cause'] = False
        sc['residual_flag'] = True
        sc['known_interventions_present'] = True
        sc['known_effects_accounted'] = True
        sc['effects_by_level'] = []
        sc['dosage_levels'] = []

    # Re-check uniqueness; if still not unique (extremely unlikely), fallback to strict template
    checks2 = {
        'A': _compatible_A(sc),
        'B': _compatible_B(sc),
        'C': _compatible_C(sc),
        'D': _compatible_D(sc),
        'E': _compatible_E(sc),
    }
    if sum(1 for k, v in checks2.items() if v) == 1 and checks2.get(method_label, False):
        return sc
    # Last resort: rebuild strictly
    return build_scenario(method_label, site_num)

def scenario_attr(method_label, site_num, key):
    """
    Return a single attribute from the cached scenario; build and cache if absent.
    Ensure scenario uniqueness for the given method_label.
    """
    cache_key = (method_label, site_num)
    if cache_key not in _SCENARIO_CACHE:
        _SCENARIO_CACHE[cache_key] = ensure_unique_scenario(method_label, site_num)
    return _SCENARIO_CACHE[cache_key].get(key, None)

def _pick_some(items, k_min, k_max):
    """
    Utility: pick k in [k_min, k_max] items randomly from items; if k_max exceeds len(items), clamp.
    """
    if not items:
        return []
    lo = max(1, k_min)
    hi = min(len(items), max(lo, k_max))
    k = random.randint(lo, hi)
    return random.sample(items, k)

def scenario_text(method_label, site_num, density):
    """
    保留旧名以兼容；建议在YAML中使用 render_scenario_text。
    """
    return render_scenario_text(method_label, site_num, density)

def render_scenario_text(method_label, site_num, density):
    """
    渲染中文描述，包含正面证据与排除性信息，确保与场景标志一致。
    density 控制可选填充块数量。
    """
    sc = _SCENARIO_CACHE.get((method_label, site_num))
    if sc is None:
        sc = ensure_unique_scenario(method_label, site_num)
        _SCENARIO_CACHE[(method_label, site_num)] = sc

    adopters_count = sc['adopters_count']
    non_adopters_count = sc['non_adopters_count']
    cv = sc['confounders_varied']
    cc = sc['confounders_constant']
    red = sc['effect_reduction_in_adopters']
    high = sc['effect_high_in_non_adopters']
    mp = sc['matched_pair']
    pair_count = sc['pair_count']
    dlev = sc['dosage_levels']
    effects = sc['effects_by_level']
    dmono = sc['dosage_monotonic']
    resid = sc['residual_flag']
    knownp = sc['known_interventions_present']
    knowne = sc['known_effects_accounted']
    conf_list = sc.get('confounders_list', [])
    uniq = sc['unique_common_cause']

    intro_tpls = [
        f"在{site_num}家工厂的同一时期进行了对照观察",
        f"针对{site_num}家工厂开展同期对比监测",
        f"对{site_num}家工厂进行了同时段的系统比对"
    ]
    count_tpls = [
        f"其中采用校准的工厂为{adopters_count}家 未采用的工厂为{non_adopters_count}家",
        f"采用校准者有{adopters_count}家 未采用者有{non_adopters_count}家",
        f"{adopters_count}家实施校准 {non_adopters_count}家未实施"
    ]
    conf_tpls_varied = [
        lambda xs: f"在不同工厂的条件存在差异 例如{','.join(xs)}",
        lambda xs: f"工况在各厂并不一致 如{','.join(xs)}",
        lambda xs: f"环境与作业安排在不同工厂存在差别 包括{','.join(xs)}"
    ]
    conf_tpls_constant = [
        lambda xs: f"除是否采用校准之外 多项条件保持一致 如{','.join(xs)}",
        lambda xs: f"各厂在已知条件上基本一致 如{','.join(xs)}",
        lambda xs: f"已控制的工况在各厂一致 包括{','.join(xs)}"
    ]
    effect_tpls_red = [
        "凡采用校准者报废率出现下降",
        "实施校准的工厂报废率有下行表现",
        "采用校准一侧的报废率呈下降趋势"
    ]
    effect_tpls_high = [
        "未采用者报废率维持高位",
        "未实施校准的工厂报废率仍较高",
        "未采用一侧的报废率保持在高水平"
    ]
    mp_tpls = [
        lambda k: f"另有{k}对工厂在校准之外其他条件一致 在这些成对对比中采用者下降未采用者不降",
        lambda k: f"存在{k}组仅在是否采用校准上有差别的配对样本 对比显示采用者下降未采用者不降",
        lambda k: f"有{k}对成对对比样本 除校准外完全相同 采用者下降未采用者不降"
    ]
    dmono_tpls = [
        lambda v, e: f"采用者的校准强度分级为{len(v)}档 例如{','.join(str(x) for x in v)} 强度越高降幅越大 如{','.join(str(x)+'%' for x in e)}",
        lambda v, e: f"在采用者中校准等级呈{len(v)}级分布 如{','.join(str(x) for x in v)} 对应降幅依次增大 例如{','.join(str(x)+'%' for x in e)}",
        lambda v, e: f"采用侧存在{len(v)}档校准等级 例如{','.join(str(x) for x in v)} 等级越高效果越强 降幅序列为{','.join(str(x)+'%' for x in e)}"
    ]
    resid_tpls = [
        lambda xs: f"多项已知措施的贡献已单独计入 如{','.join(xs)} 扣除后剩余降幅稳定出现在采用校准的工厂中",
        lambda xs: f"已知干预已被单独核算 包括{','.join(xs)} 扣除后仅在采用者一侧出现稳定剩余降幅",
        lambda xs: f"若将其他已知因素的效果扣除 如{','.join(xs)} 剩余的降幅只在采用校准的工厂中出现"
    ]
    uniq_tpls = [
        "在不同情境下观察到与是否采用校准相随的共同现象",
        "多工厂场景中出现同向变化 且其共同特征仅与采用校准相关",
        "各厂的同向变化与是否采用校准相联系"
    ]

    parts = [random.choice(intro_tpls), random.choice(count_tpls)]
    # Confounders block
    if cv and not cc:
        parts.append(random.choice(conf_tpls_varied)(conf_list if conf_list else ['温度','湿度']))
    elif cc and not cv:
        parts.append(random.choice(conf_tpls_constant)(conf_list if conf_list else ['温度','湿度']))
    else:
        parts.append("部分条件一致 也有部分差异")
    # Effects basic blocks
    if red:
        parts.append(random.choice(effect_tpls_red))
    if high:
        parts.append(random.choice(effect_tpls_high))
    # Matched pairs (必然出现当标志为真)
    if mp and pair_count > 0:
        parts.append(random.choice(mp_tpls)(pair_count))
    # Monotonic graded evidence（必然出现当标志为真）
    if dmono and isinstance(dlev, list) and len(dlev) >= 3 and isinstance(effects, list) and len(effects) == len(dlev):
        parts.append(random.choice(dmono_tpls)(dlev, effects))
    # Residuals after known measures（必然出现当标志为真）
    if resid and knownp and knowne:
        parts.append(random.choice(resid_tpls)(conf_list if conf_list else ['已知措施']))
    # Unique/common co-occurrence note for A/C（必然出现当标志为真）
    if uniq:
        parts.append(random.choice(uniq_tpls))

    # 排除性信息（否定性提示，严格与标志一致）
    negative_parts = []
    if not mp:
        negative_parts.append("未进行成对配对对比或相关配对证据不足")
    if not dmono:
        negative_parts.append("未设置强度分级或未观察到随强度单调共变")
    if not (knownp and knowne):
        negative_parts.append("其他已知干预未单独核算")
    if not uniq:
        negative_parts.append("未识别出仅与是否采用校准相连的共同特征")

    # 中性填充
    optional_pool = []
    optional_pool.extend(_pick_some(effect_tpls_red, 1, 2) if red else [])
    optional_pool.extend(_pick_some(effect_tpls_high, 1, 2) if high else [])
    optional_context = [
        "统计周期覆盖整周与夜班 观察口径一致",
        "各厂报表口径统一 采集频次一致",
        "样本期内无重大设备变更 记录真实有效"
    ]
    optional_pool.extend(_pick_some(optional_context, 1, 2))

    # 控制最终块数，保留两条排他信息
    if len(negative_parts) < 2:
        extra_neg = negative_parts
    else:
        extra_neg = random.sample(negative_parts, k=2)
    parts.extend(extra_neg)

    max_extra = max(0, density - (len(parts)))
    extra = optional_pool[:max_extra]
    parts.extend(extra)

    return "；".join(parts) + "。"

# ---------- Method legend (static text, aligned with logic) ----------

def method_legend():
    return (
        "求同法 在不同工厂条件存在差异时且凡采用校准者均出现同向下降且该共同现象仅与是否采用校准相关；"
        "求异法 在其他条件保持一致的成对对比中仅是否采用校准一项的差异导致结果差异；"
        "并进法 同时具备前述求同与求异的双重证据；"
        "共变法 采用强度分级并观察到效果随强度呈单调共变 强度越高降幅越大；"
        "剩余法 多项已知措施的贡献已单独核算 扣除后仅在采用者一侧出现稳定剩余降幅"
    )

def method_legend_text():
    return method_legend()

# ---------- Compatibility checks ----------

def compute_method_label(adopters_count,
                         non_adopters_count,
                         confounders_varied,
                         confounders_constant,
                         effect_reduction_in_adopters,
                         effect_high_in_non_adopters,
                         matched_pair,
                         dosage_levels,
                         effects_by_level,
                         dosage_monotonic,
                         unique_common_cause,
                         residual_flag,
                         known_interventions_present,
                         known_effects_accounted):
    """
    Compute the single best-fitting Mill’s method label A/B/C/D/E given scenario flags.
    """
    sc = {
        'adopters_count': adopters_count,
        'non_adopters_count': non_adopters_count,
        'confounders_varied': confounders_varied,
        'confounders_constant': confounders_constant,
        'effect_reduction_in_adopters': effect_reduction_in_adopters,
        'effect_high_in_non_adopters': effect_high_in_non_adopters,
        'matched_pair': matched_pair,
        'dosage_levels': dosage_levels if dosage_levels is not None else [],
        'effects_by_level': effects_by_level if effects_by_level is not None else [],
        'dosage_monotonic': dosage_monotonic,
        'unique_common_cause': unique_common_cause,
        'residual_flag': residual_flag,
        'known_interventions_present': known_interventions_present,
        'known_effects_accounted': known_effects_accounted
    }
    candidates = []
    if _compatible_A(sc):
        candidates.append('A')
    if _compatible_B(sc):
        candidates.append('B')
    if _compatible_C(sc):
        candidates.append('C')
    if _compatible_D(sc):
        candidates.append('D')
    if _compatible_E(sc):
        candidates.append('E')
    if len(candidates) == 1:
        return candidates[0]
    # Fallback (should be rare if assertion is enforced)
    return random.choice(candidates) if candidates else 'E'

def verify_unique_label(methods_labels,
                        adopters_count,
                        non_adopters_count,
                        confounders_varied,
                        confounders_constant,
                        effect_reduction_in_adopters,
                        effect_high_in_non_adopters,
                        matched_pair,
                        dosage_levels,
                        effects_by_level,
                        dosage_monotonic,
                        unique_common_cause,
                        residual_flag,
                        known_interventions_present,
                        known_effects_accounted):
    """
    Verify that exactly one of A/B/C/D/E is compatible with the given scenario flags.
    """
    sc = {
        'adopters_count': adopters_count,
        'non_adopters_count': non_adopters_count,
        'confounders_varied': confounders_varied,
        'confounders_constant': confounders_constant,
        'effect_reduction_in_adopters': effect_reduction_in_adopters,
        'effect_high_in_non_adopters': effect_high_in_non_adopters,
        'matched_pair': matched_pair,
        'dosage_levels': dosage_levels if dosage_levels is not None else [],
        'effects_by_level': effects_by_level if effects_by_level is not None else [],
        'dosage_monotonic': dosage_monotonic,
        'unique_common_cause': unique_common_cause,
        'residual_flag': residual_flag,
        'known_interventions_present': known_interventions_present,
        'known_effects_accounted': known_effects_accounted
    }
    checks = {
        'A': _compatible_A(sc),
        'B': _compatible_B(sc),
        'C': _compatible_C(sc),
        'D': _compatible_D(sc),
        'E': _compatible_E(sc),
    }
    return sum(1 for k in methods_labels if checks.get(k, False)) == 1

def compute_impossible_labels(methods_labels,
                              adopters_count,
                              non_adopters_count,
                              confounders_varied,
                              confounders_constant,
                              effect_reduction_in_adopters,
                              effect_high_in_non_adopters,
                              matched_pair,
                              dosage_levels,
                              effects_by_level,
                              dosage_monotonic,
                              unique_common_cause,
                              residual_flag,
                              known_interventions_present,
                              known_effects_accounted):
    """
    Return a sorted list (alphabetical) of labels that are NOT compatible with the scenario.
    Under uniqueness, this should be all labels except the true one.
    """
    true_lbl = compute_method_label(adopters_count, non_adopters_count,
                                    confounders_varied, confounders_constant,
                                    effect_reduction_in_adopters, effect_high_in_non_adopters,
                                    matched_pair, dosage_levels, effects_by_level, dosage_monotonic,
                                    unique_common_cause, residual_flag,
                                    known_interventions_present, known_effects_accounted)
    return sorted([x for x in methods_labels if x != true_lbl])

def verify_impossible_labels_equal(methods_labels,
                                   adopters_count,
                                   non_adopters_count,
                                   confounders_varied,
                                   confounders_constant,
                                   effect_reduction_in_adopters,
                                   effect_high_in_non_adopters,
                                   matched_pair,
                                   dosage_levels,
                                   effects_by_level,
                                   dosage_monotonic,
                                   unique_common_cause,
                                   residual_flag,
                                   known_interventions_present,
                                   known_effects_accounted,
                                   ans_list):
    """
    Compare user answer list to the computed impossible labels.
    Avoid using Python built-ins inside YAML by offloading here.
    """
    computed = compute_impossible_labels(methods_labels,
                                         adopters_count,
                                         non_adopters_count,
                                         confounders_varied,
                                         confounders_constant,
                                         effect_reduction_in_adopters,
                                         effect_high_in_non_adopters,
                                         matched_pair,
                                         dosage_levels,
                                         effects_by_level,
                                         dosage_monotonic,
                                         unique_common_cause,
                                         residual_flag,
                                         known_interventions_present,
                                         known_effects_accounted)
    return sorted(list(ans_list)) == computed

# ---------- Output formatting helpers ----------

def format_bracket_ans(ans):
    """
    Format answer as [[X]] to meet strict evaluation format.
    """
    return f"[[{str(ans)}]]"

def format_list_bracket(lst):
    """
    Format a list like ['A','B','C'] as [[A,B,C]] with alphabetical order.
    """
    ordered = sorted(lst)
    return "[[" + ",".join(ordered) + "]]"