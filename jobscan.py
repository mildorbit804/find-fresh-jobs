#!/usr/bin/env python3
"""寻找新岗位（find-fresh-jobs）：管配置、黑名单、关键词、投过记录、看过记录、查找清单，生成页面注入文件，保存扫描结果。

用法（代码或用例有改动时自动先跑全部用例，未改动时复用通过指纹；不过就停，没有跳过的办法）：
  python3 jobscan.py config                          看配置；没填的会提示要问使用者什么
  python3 jobscan.py config --days 7 --mode company  设天数和拦法（company=拦整家公司，company_job=只拦这一个岗位）
  python3 jobscan.py config --boss-active week|off    Boss 详情复核时 HR 活跃度门槛（默认 week=只留1周内活跃，排除2周内/本月及更早）
  python3 jobscan.py config --boss-rest ask|exclude   Boss 详情复核时两处均未写明双休：ask=标待核（默认），exclude=直接排除
  python3 jobscan.py config --verify skip|stop        碰到安全验证时：skip=先跳过这个平台做下一件（默认），stop=全部停下
  python3 jobscan.py config --first boss|zhilian      「两边都扫」时先扫哪个平台
  python3 jobscan.py config --start all|ask           说「开始」时：all=两边全部标签直接扫，ask=先问这次扫哪些
  python3 jobscan.py config --refresh latest|first    智联凌晨刷新的岗位：latest=按刷新时间算（默认，防误伤），first=改按首次发布算
  python3 jobscan.py config --freq 14,3|off          智联高频刷新老岗：14 天内观测到刷新达 3 次及以上跳过（默认 14,3；可调如 14,5 或 off）
  python3 jobscan.py config --boss-freq 14,3|off     Boss 高频换号老岗：14 天内换新编号达 3 次及以上且 HR/薪资未变跳过（默认 14,3；可调或 off）
  python3 jobscan.py config --rename-freq 60,3,remind|skip|off   同公司同方向反复换名挂岗：60 天内换过 3 个及以上不同岗名时标出提醒或自动跳过（默认 60,3,remind；可改 skip 或 off）
  python3 jobscan.py config --seen-change on|off     同公司同岗位重发时若招聘人/薪资/经验/学历变动，放行并标出差异（默认 on；可关 off）
  python3 jobscan.py config --reappear 365|off        看过记录久别重逢：连续 365 天未见再重现时放行提醒（默认 365；始终跳过为 off）
  python3 jobscan.py config --old 30,365|off          智联首次发布超过 30 天、不超过 365 天的算老岗位跳过（off=不按首次发布筛，默认）
  python3 jobscan.py block list                      列黑名单
  python3 jobscan.py block add 公司 [岗位]            加一条（拦法是 company_job 时必须写岗位）
  python3 jobscan.py block add --id 岗位编号或链接     从保存过的结果里找公司和岗位，加一条
  python3 jobscan.py block remove 序号               删一条（序号看 block list）
  python3 jobscan.py alias list|add|remove           管理同公司别名组（品牌名与工商全称对不上时用）
  python3 jobscan.py keyword list                    列不想看的词（岗位标题含这些词就跳过）
  python3 jobscan.py keyword add [--tag 标签] 词…     加词（不写 --tag 为全部标签共用）
  python3 jobscan.py keyword remove [--tag 标签] 词或序号   删词
  python3 jobscan.py keyword summary|preview         汇总已有标题或只读预览一个或多个词会命中哪些岗位
  python3 jobscan.py watch list                      列关注清单（帮盯某些公司和关键词，命中仅高亮提醒，不替代筛选）
  python3 jobscan.py watch add --company 公司…       加关注公司（或 --word 词…，支持同时传）
  python3 jobscan.py watch remove 序号或名称          删关注项（序号看 watch list）
  python3 jobscan.py applied list                    列投过记录
  python3 jobscan.py applied add --id 岗位编号或链接   从保存过的结果里找公司和岗位，记为投过
  python3 jobscan.py applied add 公司 岗位 [--platform boss|zhilian] [--link 链接] [--date YYYY-MM-DD]   手动记一条
  python3 jobscan.py applied sync 文件.json          从只读导出的投递名单同步已投记录
  python3 jobscan.py applied remove 序号             删一条（记错了时用）
  python3 jobscan.py find [--company 公司] [--job 岗位] | --batch 条件.json   在已保存结果里查找（每批最多 3 个条件）
  python3 jobscan.py profile [show|set|clear]         管理精炼规则、经验包选择与个人经历档案
  python3 jobscan.py company [list|get|check|save|remove]   管理已核查公司的本地速查备忘
  python3 jobscan.py review [status|next|mark|jd|archive] 管理精炼复核断点进度、详情 JD 查重与复核归档校验
  python3 jobscan.py seen                            看过的记录有多少条
  python3 jobscan.py seen clear                      清空看过的记录（想全部重新看一遍时用）
  python3 jobscan.py task set 项 [项…]               记下使用者交代的几件事，按顺序做（项：boss:标签、zhilian:标签、boss:全部、两边；两边按 --first 的先后）
  python3 jobscan.py task tags 序号 标签 [标签…]       把「全部标签」那件换成页面上读到的各个标签（window.__sTags()）
  python3 jobscan.py task                            看任务记录和各件状态
  python3 jobscan.py task resume                     使用者说「继续」时用：从第一件没做完的接着做
  python3 jobscan.py task done|fail|verify 序号 [原因] 手动记一件做完 / 没做完 / 碰到安全验证（save 会自动记做完）
  python3 jobscan.py task login 序号                  这件的平台没登录：全部停下，等使用者登录好、核实了再继续
  python3 jobscan.py inject boss|zhilian             生成注入文件，打印页面应返回的版本
  python3 jobscan.py save boss|zhilian 文件 [文件…]   把 get_page_text 取回的文字存成结果
  python3 jobscan.py test                            只跑用例

数据都在 data/ 下（config.json、blacklist.json、applied.json、seen.json、progress.json、profile.json、companies.json、review.json、backups/、inject_*.js、results/），不提交到仓库。
"""
import datetime
import difflib
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLATFORMS = {'boss': 'Boss直聘', 'zhilian': '智联招聘'}
PLATFORM_ALIAS = {'boss': 'boss', 'boss直聘': 'boss', 'zhilian': 'zhilian', '智联': 'zhilian', '智联招聘': 'zhilian'}
MODES = {'company': '拦整家公司', 'company_job': '只拦这一个岗位', 'ask': '每次拉黑时问：整家公司，还是只这一个岗位'}
MODE_ALIAS = {'company': 'company', 'company_job': 'company_job', '公司': 'company', '拦公司': 'company',
              '整家公司': 'company', '拦整家公司': 'company', '这一个岗位': 'company_job', '只拦这一个岗位': 'company_job',
              '公司+岗位': 'company_job', '拦公司+岗位': 'company_job',
              'ask': 'ask', '每次问': 'ask', '每次拉黑时问': 'ask', '问我': 'ask'}
LINK = {'boss': 'https://www.zhipin.com/job_detail/{}.html', 'zhilian': 'https://www.zhaopin.com/jobdetail/{}.htm'}
ASK_DAYS = '天数没设：先问使用者「只看几天内发布的岗位？」（推荐 7 天），再执行 config --days N'
ASK_MODE = ('拦法没设：先问使用者「拉黑时拦整家公司，还是只拦这家公司的这个岗位，还是每次拉黑时再问？」，'
            '再执行 config --mode company（拦整家公司）、config --mode company_job（只拦这一个岗位）或 config --mode ask（每次问）')
# 拦法是「每次问」时，每加一条都要先问使用者范围，再带 --only 或 --whole；不带就不加（免得没问就替使用者定了范围）。
ASK_SCOPE = ('拦法是每次问：先问使用者「是只不看这一个岗位，还是这家公司都不看？」，'
             '再执行 block add --only 公司 岗位（只拦这一个岗位）或 block add --whole 公司（整家公司）')
# 碰到安全验证时怎么办，使用者第一次用时选；没选、说不知道或「你定」都按 skip。两种都不替使用者过验证。
VERIFY = {'skip': '先跳过这个平台，做下一件，最后一起说明哪件没做完', 'stop': '全部停下，等使用者处理完验证再继续'}
VERIFY_ALIAS = {'skip': 'skip', 'stop': 'stop', 'a': 'skip', 'b': 'stop', '跳过': 'skip', '先跳过': 'skip',
                '停下': 'stop', '全部停下': 'stop'}
ASK_FIRST = ('先扫哪个平台没选：先问使用者「两边都扫的时候，先扫 Boss直聘，还是先扫智联招聘？」，再执行 config --first boss 或 zhilian'
             '（使用者说你定、都行，写 boss）')
REFRESH = {'latest': '凌晨自动刷新的也按刷新时间算天数（默认）', 'first': '凌晨自动刷新的改按首次发布时间算天数'}
FREQ_DEFAULT = (14, 3)
BOSS_FREQ_DEFAULT = (14, 3)
RENAME_FREQ_DEFAULT = (60, 3, 'remind')
RENAME_EARLY_DAYS = 7
RENAME_MODE_ALIAS = {'skip': 'skip', '跳过': 'skip', 'remind': 'remind', '提醒': 'remind'}
REAPPEAR_DEFAULT = 365
SEEN_CHANGE = {'on': '同公司同岗位重发时若招聘人/薪资/经验/学历变动，放行并标出差异提醒',
               'off': '同公司同岗位重发时不对比变动，始终按看过跳过'}
SEEN_CHANGE_ALIAS = {'on': 'on', '开启': 'on', '开': 'on', 'remind': 'on', '提醒': 'on',
                     'off': 'off', '关闭': 'off', '关': 'off', 'skip': 'off', '跳过': 'off'}
BOSS_ACTIVE = {
    'today': '只留今天内活跃的 HR（在线/刚刚/今日）',
    '3d': '只留 3 日内活跃的 HR（排除 3 日前）',
    'week': '只留 1 周内活跃的 HR，排除「2 周内活跃」「本月活跃」及更早',
    '2w': '只留 2 周内活跃的 HR（排除「本月活跃」及更早）',
    'month': '只留本月内活跃的 HR（排除更早）',
    'off': '不按 HR 活跃度排除',
}
BOSS_ACTIVE_ALIAS = {
    'today': 'today', '今日': 'today', '今天': 'today', '1d': 'today', '1': 'today',
    '3d': '3d', '3天': '3d', '3日': '3d', '三日': '3d', '3': '3d',
    'week': 'week', '1w': 'week', '7d': 'week', '7天': 'week', '7': 'week', '1周': 'week', '一周': 'week', '本周': 'week', '默认': 'week',
    '2w': '2w', '14d': '2w', '14天': '2w', '14': '2w', '2周': '2w', '两周': '2w',
    'month': 'month', '30d': 'month', '30天': 'month', '30': 'month', '1月': 'month', '一月': 'month', '本月': 'month',
    'off': 'off', '不限': 'off', '不筛': 'off', '关闭': 'off', '全部': 'off',
}
BOSS_REST = {
    'ask': '岗位页与公司主页均未写明双休时标为待核，交由使用者决定',
    'exclude': '要求双休时，Boss 岗位页与公司主页均未写明双休直接排除',
}
BOSS_REST_ALIAS = {
    'ask': 'ask', '待核': 'ask', '标待核': 'ask', '默认': 'ask',
    'exclude': 'exclude', '排除': 'exclude', '直接排除': 'exclude',
}
START = {'all': '两边全部标签直接扫（按先扫平台的先后）', 'ask': '先问使用者这次扫哪些'}
ASK_START = ('全部标签第一次扫通了：问使用者「以后说『开始』，就把两边全部标签都扫完，不再一件件问，行不行？」'
             '，同意执行 config --start all，不同意执行 config --start ask')
BACKUP_FILES = {'config.json', 'blacklist.json', 'applied.json', 'seen.json', 'progress.json', 'profile.json', 'companies.json', 'review.json'}


class Stop(Exception):
    """要停下来问使用者或重来的情况，退出码 2。"""


def data_dir():
    return os.environ.get('JOBSCAN_DATA') or os.path.join(HERE, 'data')


def path(*parts):
    return os.path.join(data_dir(), *parts)


def load(name, default):
    try:
        with open(path(name), encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def dump(name, obj):
    os.makedirs(data_dir(), exist_ok=True)
    target = path(name)
    if name in BACKUP_FILES and os.path.exists(target):
        bdir = path('backups')
        os.makedirs(bdir, exist_ok=True)
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        shutil.copy2(target, os.path.join(bdir, '%s_%s' % (stamp, name)))
        old_baks = sorted(glob.glob(os.path.join(bdir, '*_' + name)))
        for p in old_baks[:-30]:
            os.remove(p)
    tmp = path(name + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, target)


def norm(s):
    return re.sub(r'\s', '', str(s or '')).lower()


def need_config():
    cfg = load('config.json', {})
    if not (isinstance(cfg.get('days'), int) and cfg['days'] >= 1):
        raise Stop(ASK_DAYS)
    if cfg.get('mode') not in MODES:
        raise Stop(ASK_MODE)
    return cfg


def jobless(cfg, bl):
    return [i + 1 for i, b in enumerate(bl) if cfg.get('mode') == 'company_job' and not b.get('job')]


# ---------- 公司、岗位比对 ----------
# co_norm、co_eq、job_norm 和 page/common.js 的 __sCoNorm、__sCoEq、__sJobNorm 是同一套规则（用例会两边对照），
# 投过、看过、重复都用它认「同一家公司」，和黑名单一致。
CO_TYPE = re.compile(r'(股份有限公司|有限责任公司|有限公司|分公司|总公司|集团|公司)$')
REGION = re.compile(r'([一-龥]{2,3}(省|市|自治区|区|县)?){1,2}')


def co_norm(s):
    s = re.sub(r'\s', '', str(s or ''))
    s = re.sub(r'[（(][^（()）]*[)）]', '', s)
    s = re.sub(r'(\.{2,}|…+)$', '', s).lower()
    while True:
        prev, s = s, CO_TYPE.sub('', s, count=1)
        if s == prev or len(s) <= 2:
            return s


def co_eq_n(a, b, _no_alias=False):
    """两个整理过的公司名是不是同一家：短的在长的开头，或者前面只是地名，或者属于已确认的别名组。"""
    if len(a) < 2 or len(b) < 2:
        return False
    if a == b:
        return True
    s, l = (a, b) if len(a) <= len(b) else (b, a)
    i = l.find(s)
    while i >= 0:
        if i == 0 or REGION.fullmatch(l[:i]):
            return True
        i = l.find(s, i + 1)
    if not _no_alias:
        for grp in load('config.json', {}).get('aliases') or []:
            if any(co_eq_n(a, co_norm(x), True) for x in grp) and any(co_eq_n(b, co_norm(x), True) for x in grp):
                return True
    return False


def co_eq(a, b):
    return co_eq_n(co_norm(a), co_norm(b))


# Boss 的求职期望列表会在岗位名后面加福利后缀（「行政专员-双休」「销售内勤-五险一金」），推荐列表里同一个岗位没有。
# 比对前去掉，不然换个标签同一个岗位又列一次。只去这几种词，横杠后面是别的字（「行政专员-出差补助」）不动。
JOB_TAIL = re.compile(r'(.)[-—](?:[+＋]?(?:(?:周末)?双休|[五六]险一金|五险|出差|包吃住|包吃|包住|包餐|无经验|日结|上一休一))+$')


def job_norm(s):
    s = re.sub(r'\s', '', str(s or ''))
    while JOB_TAIL.search(s):
        s = JOB_TAIL.sub(r'\1', s)
    s = re.sub(r'[（(【\[][^（()）】\]]*[)）】\]]', '', s)
    return re.sub(r'[/、\-—·|,，.。:：]', '', s).lower()


def job_key(s):
    """同一个岗位：整理后字完全一样，只是顺序不同也算（「人事行政专员」=「行政人事专员」）。不做别的模糊匹配，宁可多列一条。"""
    n = job_norm(s)
    return ''.join(sorted(n)) if len(n) >= 2 else ''


# 职位方向归类：用于识别同一家公司把同一类职位反复换名挂岗（如「人事主管」→「人事行政专员」、「销售行政专员」→「销售行政内勤」）。
# 复合词优先匹配（如「销售行政」归入销售支持，不误归人事行政）；未命中预置方向时退回「去掉职级词后的词根」比对。
ROLE_FAMILIES = (
    ('销售支持', ('销售助理', '销售内勤', '销售行政', '销售管理', '销售支持', '销售跟单', '商务助理', '商务内勤', '业务助理', '业务内勤', '跟单')),
    ('人事行政', ('人事', '人力', '招聘', 'hrbp', 'hr', '薪酬', '绩效', '员工关系', '行政', '前台', '总务', '后勤', '办公室')),
    ('财务会计', ('财务', '会计', '出纳', '审计', '税务', '成本', '总账')),
    ('采购供应链', ('采购', '供应链', '物控', 'pmc', '招采', '买手')),
    ('运营策划', ('运营', '策划', '新媒体', '社群', '推广', '文案', '内容')),
    ('客服售后', ('客服', '售后', '客户服务', '客诉')),
    ('市场品牌', ('市场', '品牌', '公关', '媒介', '会展')),
    ('法务合规', ('法务', '合规', '风控', '知识产权')),
    ('研发技术', ('前端', '后端', '全栈', 'java', 'python', 'golang', '测试', '运维', '算法', '嵌入式', '硬件', '软件开发', '工程师')),
    ('产品设计', ('产品经理', '产品助理', 'ui', 'ux', '交互', '平面设计', '视觉设计', '美工')),
)
ROLE_RANK_RE = re.compile(r'(高级|资深|初级|中级|实习生|实习|见习|储备|管培生|副|首席|执行|助理|专员|主管|经理|总监|文员|内勤|负责人|顾问|代表|岗|人员|员工|\d+[kK万]?)')


def job_role_family(s):
    n = job_norm(s)
    if not n:
        return ''
    for fam, kws in ROLE_FAMILIES:
        if any(k in n for k in kws):
            return fam
    return ''


def job_stem(s):
    n = job_norm(s)
    st = ROLE_RANK_RE.sub('', n)
    return st if len(st) >= 2 else ''


def same_role_dir(a, b):
    """两个岗位是否属于同一职位方向（用于同公司换名重挂与相近标题识别）。"""
    fa, fb = job_role_family(a), job_role_family(b)
    if fa and fb:
        return fa == fb
    if fa or fb:
        return False
    sa, sb = job_stem(a), job_stem(b)
    return bool(sa and sb and (sa == sb or sa in sb or sb in sa))


class Index:
    """投过的、看过的、这次已经留下的：按平台岗位编号找，或按同公司同岗位找。"""

    def __init__(self, entries=()):
        self.ids, self.jobs = {}, {}
        for e in entries:
            self.add(e)

    def add(self, e):
        if e.get('id'):
            self.ids[(e.get('platform'), e['id'])] = e
        k = job_key(e.get('job'))
        if k:
            self.jobs.setdefault(k, []).append((co_norm(e.get('company')), e))

    def find(self, platform, r):
        hits = self.find_all(platform, r)
        return hits[0] if hits else None

    def find_all(self, platform, r):
        out, seen_obj = [], set()
        e = self.ids.get((platform, r.get('id')))
        if e:
            out.append(e)
            seen_obj.add(id(e))
        c = co_norm(r.get('company'))
        for ec, x in self.jobs.get(job_key(r.get('job')), []):
            if co_eq_n(ec, c) and id(x) not in seen_obj:
                out.append(x)
                seen_obj.add(id(x))
        return out


def job_id(s):
    """岗位编号；给的是岗位链接就从链接里取出编号。"""
    m = re.search(r'job_?detail/([^/?#]+?)\.html?', s)
    return m.group(1) if m else s.strip()


# ---------- config ----------
def cmd_config(args):
    cfg = load('config.json', {})
    i = 0
    changed = False
    while i < len(args):
        if args[i] == '--days' and i + 1 < len(args):
            v = args[i + 1]
            if not re.fullmatch(r'\d+', v) or int(v) < 1:
                raise Stop('天数要是 1 以上的整数，收到：' + v)
            cfg['days'] = int(v)
        elif args[i] == '--mode' and i + 1 < len(args):
            v = MODE_ALIAS.get(args[i + 1])
            if not v:
                raise Stop('拦法只能是 company（拦整家公司）、company_job（只拦这一个岗位）或 ask（每次问），收到：' + args[i + 1])
            cfg['mode'] = v
        elif args[i] == '--verify' and i + 1 < len(args):
            v = VERIFY_ALIAS.get(args[i + 1].strip().lower())
            if not v:
                raise Stop('碰到验证的处理只能是 skip（先跳过这个平台）或 stop（全部停下），收到：' + args[i + 1])
            cfg['on_verify'] = v
        elif args[i] == '--first' and i + 1 < len(args):
            v = PLATFORM_ALIAS.get(args[i + 1].strip().lower())
            if not v:
                raise Stop('先扫的平台只能是 boss 或 zhilian，收到：' + args[i + 1])
            cfg['first'] = v
        elif args[i] == '--start' and i + 1 < len(args):
            v = args[i + 1].strip().lower()
            if v not in START:
                raise Stop('说「开始」时的做法只能是 all（全部标签直接扫）或 ask（先问扫哪些），收到：' + args[i + 1])
            cfg['start'] = v
        elif args[i] == '--refresh' and i + 1 < len(args):
            v = args[i + 1].strip().lower()
            if v not in REFRESH:
                raise Stop('凌晨刷新的算法只能是 latest（按刷新时间，默认）或 first（按首次发布），收到：' + args[i + 1])
            cfg['refresh'] = v
        elif args[i] == '--freq' and i + 1 < len(args):
            v = args[i + 1].strip().lower().replace('，', ',')
            if v == 'off':
                cfg['freq'] = 'off'
            else:
                m = re.fullmatch(r'(\d+),(\d+)', v)
                if not m or not (1 <= int(m.group(1)) <= 365 and 2 <= int(m.group(2)) <= 100):
                    raise Stop('高频刷新规则要写成「天数,次数」（如 14,3 或 14,5，天数 1-365、次数至少 2），或 off，收到：' + args[i + 1])
                cfg['freq'] = [int(m.group(1)), int(m.group(2))]
        elif args[i] == '--reappear' and i + 1 < len(args):
            v = args[i + 1].strip().lower()
            if v == 'off':
                cfg['reappear'] = 'off'
            else:
                if not re.fullmatch(r'\d+', v) or int(v) < 1:
                    raise Stop('久别重逢放行天数要是 1 以上的整数（比如 365），或 off，收到：' + args[i + 1])
                cfg['reappear'] = int(v)
        elif args[i] == '--old' and i + 1 < len(args):
            v = args[i + 1].strip().lower().replace('，', ',')
            if v == 'off':
                cfg.pop('old', None)
            else:
                m = re.fullmatch(r'(\d+),(\d+)', v)
                if not m or not 1 <= int(m.group(1)) < int(m.group(2)):
                    raise Stop('老岗位的范围要写成「甲,乙」两个整数、甲小于乙（比如 30,365），或 off，收到：' + args[i + 1])
                cfg['old'] = [int(m.group(1)), int(m.group(2))]
        elif args[i] == '--boss-active' and i + 1 < len(args):
            v = BOSS_ACTIVE_ALIAS.get(args[i + 1].strip().lower())
            if not v:
                raise Stop('Boss HR 活跃度只能设 today（今日）、3d（3日内）、week（1周内，默认）、2w（2周内）、month（本月内）或 off（不筛），收到：' + args[i + 1])
            cfg['boss_active'] = v
        elif args[i] == '--boss-rest' and i + 1 < len(args):
            v = BOSS_REST_ALIAS.get(args[i + 1].strip().lower())
            if not v:
                raise Stop('Boss 未写明双休的处理只能设 ask（标待核，默认）或 exclude（直接排除），收到：' + args[i + 1])
            cfg['boss_rest'] = v
        elif args[i] == '--boss-freq' and i + 1 < len(args):
            v = args[i + 1].strip().lower().replace('，', ',')
            if v == 'off':
                cfg['boss_freq'] = 'off'
            else:
                m = re.fullmatch(r'(\d+),(\d+)', v)
                if not m or not (1 <= int(m.group(1)) <= 365 and 2 <= int(m.group(2)) <= 100):
                    raise Stop('Boss 高频换号规则要写成「天数,次数」（如 14,3 或 14,5，天数 1-365、次数至少 2），或 off，收到：' + args[i + 1])
                cfg['boss_freq'] = [int(m.group(1)), int(m.group(2))]
        elif args[i] == '--rename-freq' and i + 1 < len(args):
            v = args[i + 1].strip().lower().replace('，', ',')
            if v in ('off', '关闭', '关'):
                cfg['rename_freq'] = 'off'
            elif v in RENAME_MODE_ALIAS:
                cur = rename_freq_cfg(cfg) or list(RENAME_FREQ_DEFAULT)
                cfg['rename_freq'] = [cur[0], cur[1], RENAME_MODE_ALIAS[v]]
            else:
                m = re.fullmatch(r'(\d+),(\d+)(?:,([^,]+))?', v)
                mode = RENAME_MODE_ALIAS.get(m.group(3), '') if (m and m.group(3)) else (
                    (rename_freq_cfg(cfg) or list(RENAME_FREQ_DEFAULT))[2] if m else '')
                if not m or not (1 <= int(m.group(1)) <= 365 and 2 <= int(m.group(2)) <= 100) or not mode:
                    raise Stop('反复换名规则要写成「天数,次数,skip|remind」（如 60,3,skip 或 60,3,remind）、单独 skip/remind 或 off，收到：' + args[i + 1])
                cfg['rename_freq'] = [int(m.group(1)), int(m.group(2)), mode]
        elif args[i] == '--seen-change' and i + 1 < len(args):
            v = SEEN_CHANGE_ALIAS.get(args[i + 1].strip().lower())
            if not v:
                raise Stop('换人/改薪重发提醒只能设 on（开启，默认）或 off（关闭），收到：' + args[i + 1])
            cfg['seen_change'] = v
        else:
            raise Stop('不认识的参数：' + args[i])
        changed = True
        i += 2
    if changed:
        dump('config.json', cfg)
    print('天数：' + (str(cfg['days']) + ' 天内' if cfg.get('days') else '没设'))
    print('拦法：' + MODES.get(cfg.get('mode'), '没设'))
    tk_map = cfg.get('tag_keywords') or {}
    tk_text = '；'.join('%s：%s' % (t, '、'.join(ws)) for t, ws in tk_map.items() if ws)
    print('不想看的词：' + ('、'.join(cfg.get('keywords') or []) or '没设（不按词拦）') + ('；按标签：' + tk_text if tk_text else ''))
    w = cfg.get('watch') or {}
    wc, ww = w.get('companies') or [], w.get('words') or []
    wparts = ([] if not wc else ['公司：' + '、'.join(wc)]) + ([] if not ww else ['词：' + '、'.join(ww)])
    print('关注清单：' + ('；'.join(wparts) if wparts else '没设（不额外提醒）'))
    aliases = cfg.get('aliases') or []
    print('同公司别名：' + ('；'.join(' = '.join(g) for g in aliases) if aliases else '没设'))
    print('碰到安全验证：' + VERIFY[on_verify(cfg)] + ('' if cfg.get('on_verify') in VERIFY else '（没选，按默认）'))
    print('两边都扫时：' + ('先扫' + PLATFORMS[cfg['first']] if cfg.get('first') in PLATFORMS else '先扫哪个平台没选'))
    print('说「开始」时：' + START.get(cfg.get('start'), '还没问过（全部标签第一次扫通后再问）'))
    print('智联凌晨刷新：' + REFRESH[refresh_mode(cfg)])
    fq = freq_cfg(cfg)
    print('智联高频刷新过滤：' + (
        '%d 天内观测到刷新达 %d 次及以上跳过%s' % (fq[0], fq[1], '' if isinstance(cfg.get('freq'), list) else '（未另改，按默认）')
        if fq else '不按刷新次数筛'))
    bfq = boss_freq_cfg(cfg)
    print('Boss 高频换号过滤：' + (
        '%d 天内换号达 %d 次及以上且 HR/薪资未变跳过%s' % (bfq[0], bfq[1], '' if isinstance(cfg.get('boss_freq'), list) else '（未另改，按默认）')
        if bfq else '不按换号次数筛'))
    rfq = rename_freq_cfg(cfg)
    print('同公司同方向反复换名处理：' + (
        '%d 天内同方向换过 %d 个及以上不同岗名时%s%s' % (
            rfq[0], rfq[1],
            '自动跳过（关注公司除外）' if rfq[2] == 'skip' else '标出提醒',
            '' if isinstance(cfg.get('rename_freq'), list) else '（未另改，按默认）')
        if rfq else '不按换名次数处理'))
    print('智联老岗位：' + ('首次发布超过 %d 天、不超过 %d 天的跳过' % tuple(cfg['old']) if cfg.get('old') else '不按首次发布筛'))
    rp = reappear_days(cfg)
    print('看过记录久别重逢：' + (
        '连续 %d 天未见再重现时放行提醒%s' % (rp, '' if isinstance(cfg.get('reappear'), int) else '（未另改，按默认）')
        if rp else '始终跳过（关闭久别重逢放行）'))
    sc = seen_change_cfg(cfg)
    print('看过的重发换人/改薪提醒：' + SEEN_CHANGE[sc] + ('' if cfg.get('seen_change') in SEEN_CHANGE else '（未另改，按默认）'))
    ba = boss_active(cfg)
    print('Boss HR 活跃度（开卡复核时）：' + BOSS_ACTIVE[ba] + ('' if cfg.get('boss_active') in BOSS_ACTIVE else '（未另改，按默认）'))
    br = boss_rest(cfg)
    print('Boss 未写明双休处理（复核要求双休时）：' + BOSS_REST[br] + ('' if cfg.get('boss_rest') in BOSS_REST else '（未另改，按默认）'))
    if not cfg.get('days'):
        print(ASK_DAYS)
    if cfg.get('mode') not in MODES:
        print(ASK_MODE)
    if cfg.get('first') not in PLATFORMS:
        print(ASK_FIRST)
    bad = jobless(cfg, load('blacklist.json', []))
    if bad:
        print('注意：拦法是只拦这一个岗位，黑名单第 %s 条没写岗位。问使用者：补上岗位（先 remove 再 add），还是删掉。不处理的话 inject 会停。'
              % '、'.join(map(str, bad)))
    return 0


# ---------- block ----------
def find_result_row(jid):
    jid = job_id(jid)
    for f in sorted(glob.glob(path('results', '*.json')), reverse=True):
        with open(f, encoding='utf-8') as fh:
            d = json.load(fh)
        for r in d.get('rows', []) + d.get('blocked', []) + d.get('skipped', []):
            if r['id'] == jid:
                return d['platform'], r
    return None, None


def cmd_block(args):
    bl = load('blacklist.json', [])
    sub = args[0] if args else 'list'
    if sub == 'list':
        if not bl:
            print('黑名单是空的')
        whole = ' / 整家公司' if load('config.json', {}).get('mode') == 'ask' else ''
        for i, b in enumerate(bl, 1):
            print('%d. %s%s%s' % (i, b['company'], ' / ' + b['job'] if b.get('job') else whole,
                                  '（' + b['note'] + '）' if b.get('note') else ''))
        return 0
    if sub == 'add':
        cfg = load('config.json', {})
        if cfg.get('mode') not in MODES:
            raise Stop(ASK_MODE)
        rest, note, src = args[1:], '', 'manual'
        whole, only = '--whole' in rest, '--only' in rest
        rest = [a for a in rest if a not in ('--whole', '--only')]
        if (whole or only) and cfg['mode'] != 'ask':
            raise Stop('--whole、--only 只在拦法是「每次问」时用；现在的拦法是：' + MODES[cfg['mode']])
        if whole and only:
            raise Stop('--whole 和 --only 只能选一个')
        if '--note' in rest:
            k = rest.index('--note')
            note = ' '.join(rest[k + 1:k + 2])
            rest = rest[:k] + rest[k + 2:]
        if rest[:1] == ['--id']:
            if len(rest) < 2:
                raise Stop('--id 后面要跟岗位编号')
            src, r = find_result_row(rest[1])
            if not r:
                raise Stop('在保存过的结果里找不到这个编号：' + rest[1])
            company, job = r['company'], r['job']
        else:
            if not rest:
                raise Stop('要写公司名')
            company, job = rest[0], (rest[1] if len(rest) > 1 else '')
        if cfg['mode'] == 'company':
            job = ''
        elif cfg['mode'] == 'ask':
            if not (whole or only):
                raise Stop(ASK_SCOPE)
            if whole:
                job = ''
            elif not job.strip():
                raise Stop('只拦这一个岗位，要写岗位名：block add --only 公司 岗位')
        elif not job.strip():
            raise Stop('拦法是只拦这一个岗位，要写岗位名：block add 公司 岗位')
        for i, b in enumerate(bl, 1):
            if norm(b['company']) == norm(company) and norm(b.get('job')) == norm(job):
                print('已经有了：第 %d 条 %s%s' % (i, b['company'], ' / ' + job if job else ''))
                return 0
        bl.append({'company': company.strip(), 'job': job.strip(), 'note': note, 'from': src,
                   'added': datetime.date.today().isoformat()})
        dump('blacklist.json', bl)
        print('已加：%s%s（共 %d 条）。页面上要重新贴配置：python3 jobscan.py inject 平台' % (company, ' / ' + job if job else '', len(bl)))
        return 0
    if sub == 'remove':
        if len(args) < 2 or not re.fullmatch(r'\d+', args[1]) or not 1 <= int(args[1]) <= len(bl):
            raise Stop('要写 block list 里的序号（1-%d）' % len(bl))
        b = bl.pop(int(args[1]) - 1)
        dump('blacklist.json', bl)
        print('已删：%s%s（剩 %d 条）' % (b['company'], ' / ' + b['job'] if b.get('job') else '', len(bl)))
        return 0
    raise Stop('block 后面只能是 list、add、remove')


# ---------- alias ----------
# 用户确认的同主体别名组：例如品牌简称与工商登记全称完全不同时手动关联。不靠包含关系猜测，只按用户明确加的组认。
def cmd_alias(args):
    cfg = load('config.json', {})
    aliases = [list(g) for g in (cfg.get('aliases') or [])]
    sub = args[0] if args else 'list'
    if sub == 'list':
        if not aliases:
            print('同公司别名：没设')
        for i, g in enumerate(aliases, 1):
            print('%d. %s' % (i, ' = '.join(g)))
        return 0
    if sub == 'add':
        names = []
        for a in args[1:]:
            a = a.strip()
            if a and co_norm(a) not in [co_norm(x) for x in names]:
                names.append(a)
        if len(names) < 2 or any(len(co_norm(x)) < 2 for x in names):
            raise Stop('至少写两个不同的公司名称（每个整理后不少于 2 个字）：alias add 品牌简称 公司全称')
        for i, g in enumerate(aliases, 1):
            if any(co_eq_n(co_norm(x), co_norm(y), True) for x in names for y in g):
                raise Stop('和第 %d 组别名（%s）有重合；要合并请先 alias remove %d 再重新 add' % (i, ' = '.join(g), i))
        aliases.append(names)
        cfg['aliases'] = aliases
        dump('config.json', cfg)
        print('已加同公司别名：%s（共 %d 组）。页面上要重新贴配置：python3 jobscan.py inject 平台' % (' = '.join(names), len(aliases)))
        return 0
    if sub == 'remove':
        if len(args) < 2 or not re.fullmatch(r'\d+', args[1]) or not 1 <= int(args[1]) <= len(aliases):
            raise Stop('要写 alias list 里的序号（1-%d）' % len(aliases))
        g = aliases.pop(int(args[1]) - 1)
        cfg['aliases'] = aliases
        dump('config.json', cfg)
        print('已删同公司别名：%s（剩 %d 组）。页面上要重新贴配置：python3 jobscan.py inject 平台' % (' = '.join(g), len(aliases)))
        return 0
    raise Stop('alias 后面只能是 list、add、remove')


# ---------- keyword ----------
# 不想看的词：岗位标题含这些词就跳过（页面里判断，不看公司名）。默认空，不按词拦。
# 词里不许有空白和输出用的分隔符，否则页面头行里的按词计数会对不上。
KW_BAD = re.compile(r'[\s|@=;&?:：,，]')


def _result_files(file_arg=None, all_files=False):
    """取要查阅的保存结果 json 路径列表（新保存的在前）。默认只取最新扫描日期那一轮的文件。"""
    if file_arg:
        p = file_arg[:-3] + '.json' if file_arg.endswith('.md') else file_arg
        if not os.path.exists(p):
            raise Stop('找不到结果文件：' + file_arg)
        return [p]
    files = sorted(glob.glob(path('results', '*.json')), reverse=True)
    if not files:
        raise Stop('还没有保存过扫描结果，先扫完并 save')
    if all_files:
        return files
    latest_day = os.path.basename(files[0])[:8]
    return [f for f in files if os.path.basename(f)[:8] == latest_day]


def _pop_opt(args, flag, needs_val=True):
    """从参数列表中弹出 --flag [val]，返回 (val_or_bool, 剩余参数)。"""
    if flag not in args:
        return (None if needs_val else False), args
    k = args.index(flag)
    if not needs_val:
        return True, args[:k] + args[k + 1:]
    if k + 1 >= len(args):
        raise Stop(flag + ' 后面要写内容')
    return args[k + 1].strip(), args[:k] + args[k + 2:]


def cmd_keyword(args):
    cfg = load('config.json', {})
    kws = list(cfg.get('keywords') or [])
    tmap = {k: list(v) for k, v in (cfg.get('tag_keywords') or {}).items() if v}
    sub = args[0] if args else 'list'
    rest = args[1:]
    tag, rest = _pop_opt(rest, '--tag')
    fn, rest = _pop_opt(rest, '--file')
    if sub == 'list':
        if tag:
            tws = tmap.get(tag, [])
            if not tws:
                print('标签「%s」下没有屏蔽词' % tag)
            for i, w in enumerate(tws, 1):
                print('%d. %s' % (i, w))
            return 0
        if not kws and not tmap:
            print('不想看的词：没设，不按词拦')
        for i, w in enumerate(kws, 1):
            print('%d. %s' % (i, w))
        for t, tws in tmap.items():
            print('标签「%s」：%s' % (t, '、'.join('%d.%s' % (i, w) for i, w in enumerate(tws, 1))))
        return 0
    if sub == 'summary':
        files = _result_files(fn)
        by_tag = {}
        for f in files:
            d = json.load(open(f, encoding='utf-8'))
            t = d.get('tag') or '当前列表'
            bucket = by_tag.setdefault(t, {'seen': set(), 'titles': {}})
            for r in d.get('rows', []):
                key = (co_norm(r.get('company')), job_norm(r.get('job')))
                if key in bucket['seen']:
                    continue
                bucket['seen'].add(key)
                title = r.get('job') or ''
                grp = bucket['titles'].setdefault(title, [])
                grp.append(r.get('company') or '')
        print('标题分布汇总（来源：%s）：' % '、'.join(os.path.basename(f) for f in files))
        for t, info in by_tag.items():
            ranked = sorted(info['titles'].items(), key=lambda kv: (-len(kv[1]), kv[0]))[:15]
            print('- %s（共 %d 个不同岗位）：%s' % (
                t, len(info['seen']),
                '；'.join('%s（%d条，如 %s）' % (ttl, len(cs), cs[0]) for ttl, cs in ranked) or '无'))
        return 0
    if sub == 'preview':
        words = [w.strip() for w in rest if w.strip()]
        if not words:
            raise Stop('要写想预览的词：keyword preview [--tag 标签] 词 [词…]')
        files = _result_files(fn)
        docs = [json.load(open(f, encoding='utf-8')) for f in files]
        for w in words:
            hits, seen_ids = [], set()
            for d in docs:
                t = d.get('tag') or '当前列表'
                if tag and t != tag:
                    continue
                for r in d.get('rows', []):
                    if norm(w) in norm(r.get('job')) and (d.get('platform'), r.get('id')) not in seen_ids:
                        seen_ids.add((d.get('platform'), r.get('id')))
                        hits.append((t, r['company'], r['job']))
            print('只读预览「%s」%s：共命中 %d 条（仅按岗位标题字面包含，不含公司名；否定表述如“非%s”也会命中）。' % (
                w, '（限标签「%s」）' % tag if tag else '（全部标签）', len(hits), w))
            for t, co, jb in hits[:5]:
                print('  - [%s] %s / %s' % (t, co, jb))
        return 0
    if sub == 'add':
        words = [w.strip() for w in rest]
        if not words:
            raise Stop('要写词：keyword add [--tag 标签] 词 [词…]')
        for w in words:
            if not w or KW_BAD.search(w) or len(w) > 20:
                raise Stop('词里不能有空格和 | @ = ; & ? : , 这些符号，也不能超过 20 个字，收到：' + w)
        target = list(tmap.get(tag, [])) if tag else kws
        added = []
        for w in words:
            if not any(norm(w) == norm(x) for x in target):
                target.append(w)
                added.append(w)
        if tag:
            tmap[tag] = target
            cfg['tag_keywords'] = tmap
        else:
            cfg['keywords'] = target
        dump('config.json', cfg)
        scope = '标签「%s」' % tag if tag else '全局'
        print('已加（%s）：%s（共 %d 个：%s）。页面上要重新贴配置：python3 jobscan.py inject 平台'
              % (scope, '、'.join(added) or '没有新词', len(target), '、'.join(target)))
        return 0
    if sub == 'remove':
        if not rest:
            raise Stop('要写词或 keyword list 里的序号')
        t = rest[0].strip()
        target = list(tmap.get(tag, [])) if tag else kws
        hit = [x for x in target if norm(x) == norm(t)]
        if hit:
            w = hit[0]
        elif re.fullmatch(r'\d+', t) and 1 <= int(t) <= len(target):
            w = target[int(t) - 1]
        else:
            raise Stop('没有这个词：%s（看 keyword list）' % t)
        target.remove(w)
        if tag:
            if target:
                tmap[tag] = target
            else:
                tmap.pop(tag, None)
            if tmap:
                cfg['tag_keywords'] = tmap
            else:
                cfg.pop('tag_keywords', None)
        else:
            cfg['keywords'] = target
        dump('config.json', cfg)
        print('已删：%s（剩 %d 个）。页面上要重新贴配置：python3 jobscan.py inject 平台' % (w, len(target)))
        return 0
    raise Stop('keyword 后面只能是 list、add、remove、summary、preview')


# ---------- watch ----------
# 关注清单：帮盯特定公司（沿用 co_eq 比对）和特定词（匹配岗位名、技能标签、描述开头）。
# 默认空；只高亮提醒、不替代筛选，也不会绕过黑名单/投过/看过。
WATCH_WORD_BAD = re.compile(r'[\s|]')


def _watch_items(cfg):
    w = cfg.get('watch') or {}
    return list(w.get('companies') or []), list(w.get('words') or [])


def cmd_watch(args):
    cfg = load('config.json', {})
    companies, words = _watch_items(cfg)
    sub = args[0] if args else 'list'
    if sub == 'list':
        items = [('公司', c) for c in companies] + [('词', w) for w in words]
        if not items:
            print('关注清单是空的')
            return 0
        for i, (kind, val) in enumerate(items, 1):
            print('%d. [%s] %s' % (i, kind, val))
        return 0
    if sub == 'add':
        mode, new_c, new_w = None, [], []
        for a in args[1:]:
            if a in ('--company', '--word'):
                mode = a
            elif mode == '--company':
                new_c.append(a.strip())
            elif mode == '--word':
                new_w.append(a.strip())
            else:
                raise Stop('要写 --company 公司名 或 --word 关键词：watch add --company 公司 --word 词')
        if not new_c and not new_w:
            raise Stop('要写关注的公司或词：watch add --company 公司 [公司…] 或 watch add --word 词 [词…]')
        for c in new_c:
            if not c or len(c) > 60:
                raise Stop('公司名不能为空且不能超过 60 个字')
        for w in new_w:
            if not w or WATCH_WORD_BAD.search(w) or len(w) > 20:
                raise Stop('关注词里不能有空格或 |，也不能超过 20 个字，收到：' + w)
        added = []
        for c in new_c:
            if not any(norm(c) == norm(x) for x in companies):
                companies.append(c)
                added.append('公司:' + c)
        for w in new_w:
            if not any(norm(w) == norm(x) for x in words):
                words.append(w)
                added.append('词:' + w)
        cfg['watch'] = {'companies': companies, 'words': words}
        dump('config.json', cfg)
        print('已加关注：%s（当前共 %d 家公司、%d 个词）。下次 save 生效。'
              % ('、'.join(added) or '没有新增', len(companies), len(words)))
        return 0
    if sub == 'remove':
        if len(args) < 2:
            raise Stop('要写序号或名称（看 watch list）')
        t = args[1].strip()
        items = [('companies', c) for c in companies] + [('words', w) for w in words]
        if re.fullmatch(r'\d+', t) and 1 <= int(t) <= len(items):
            kind, val = items[int(t) - 1]
            (companies if kind == 'companies' else words).remove(val)
        else:
            hit = [(k, v) for k, v in items if norm(v) == norm(t)]
            if not hit:
                raise Stop('关注清单里找不到：%s（看 watch list）' % t)
            for kind, val in hit:
                (companies if kind == 'companies' else words).remove(val)
            val = '、'.join(v for _, v in hit)
        cfg['watch'] = {'companies': companies, 'words': words}
        dump('config.json', cfg)
        print('已取消关注：%s（剩 %d 家公司、%d 个词）' % (val, len(companies), len(words)))
        return 0
    raise Stop('watch 后面只能是 list、add、remove')


# ---------- applied ----------
# 投过记录：使用者说投了哪个，就记下来；之后两个平台扫到同公司同岗位都跳过。
def _parse_date(s):
    if not s or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(s).strip()):
        raise Stop('日期要写成 YYYY-MM-DD（比如 2026-11-16），收到：' + str(s))
    try:
        d = datetime.date.fromisoformat(str(s).strip())
    except ValueError:
        raise Stop('日期无效：' + str(s))
    if d > datetime.date.today():
        raise Stop('投递日期不能晚于今天：' + str(s))
    return d.isoformat()


def cmd_applied(args):
    al = load('applied.json', [])
    sub = args[0] if args else 'list'
    if sub == 'list':
        if not al:
            print('投过记录是空的')
        for i, a in enumerate(al, 1):
            print('%d. %s %s %s / %s%s' % (i, a['date'], PLATFORMS.get(a.get('platform'), '平台没写'), a['company'], a['job'],
                                           '  ' + a['link'] if a.get('link') else ''))
        return 0
    if sub == 'add':
        rest = args[1:]
        dt_val, rest = _pop_opt(rest, '--date')
        use_date = _parse_date(dt_val) if dt_val is not None else datetime.date.today().isoformat()
        if rest[:1] == ['--id']:
            if len(rest) < 2:
                raise Stop('--id 后面要跟岗位编号或岗位链接')
            p, r = find_result_row(rest[1])
            if not r:
                raise Stop('在保存过的结果里找不到这个编号：' + rest[1])
            e = dict({'platform': p, 'id': r['id'], 'company': r['company'], 'job': r['job'], 'link': r.get('link', '')}, **cmp_fields(r))
        else:
            opt = {}
            for k in ('--platform', '--link'):
                if k in rest:
                    i = rest.index(k)
                    opt[k] = ' '.join(rest[i + 1:i + 2]).strip()
                    rest = rest[:i] + rest[i + 2:]
            if len(rest) < 2 or not rest[0].strip() or not rest[1].strip():
                raise Stop('要写公司和岗位：applied add 公司 岗位（或 applied add --id 岗位编号）')
            p = opt.get('--platform', '')
            if p and p not in PLATFORMS:
                raise Stop('平台只能是 boss 或 zhilian，收到：' + p)
            link = opt.get('--link', '')
            e = {'platform': p, 'id': job_id(link) if link else '', 'company': rest[0].strip(), 'job': rest[1].strip(), 'link': link}
        old = Index(al).find(e['platform'], e)
        if old:
            print('已经记过了：第 %d 条 %s / %s（%s）' % (al.index(old) + 1, old['company'], old['job'], old['date']))
            return 0
        e['date'] = use_date
        al.append(e)
        dump('applied.json', al)
        print('已记为投过：%s / %s（共 %d 条）。以后两个平台扫到同公司同岗位都跳过。' % (e['company'], e['job'], len(al)))
        return 0
    if sub == 'sync':
        if len(args) < 2:
            raise Stop('要写导出的投递名单 json 文件：applied sync 名单.json')
        try:
            payload = json.load(open(args[1], encoding='utf-8'))
        except (OSError, json.JSONDecodeError) as err:
            raise Stop('读取名单失败：' + str(err))
        rows = payload.get('rows') if isinstance(payload, dict) else None
        if not isinstance(rows, list) or (isinstance(payload.get('total'), int) and payload['total'] != len(rows)):
            raise Stop('名单格式不对或分页总数与行数不符，整批未导入')
        idx = Index(al)
        added = updated = 0
        today = datetime.date.today().isoformat()
        for row in rows:
            if not isinstance(row, dict) or not str(row.get('company') or '').strip() or not str(row.get('job') or '').strip():
                raise Stop('名单每条都要有非空的 company 和 job')
            dt_raw = row.get('appliedAt') or row.get('date')
            dt_clean = _parse_date(str(dt_raw)[:10]) if dt_raw else ''
            p = row.get('platform') if row.get('platform') in PLATFORMS else ''
            link = str(row.get('link') or '').strip()
            item = {'platform': p, 'id': job_id(link) if link else '', 'company': row['company'].strip(), 'job': row['job'].strip(),
                    'link': link, 'date': dt_clean or today, 'dated': bool(dt_clean)}
            old = idx.find(p, item)
            if not old:
                al.append(item)
                idx.add(item)
                added += 1
            elif dt_clean and (not old.get('dated', True) or dt_clean > (old.get('date') or '')):
                old['date'] = dt_clean
                old['dated'] = True
                updated += 1
        dump('applied.json', al)
        print('已同步投递名单：读入 %d 条，新增 %d 条，补全/更新日期 %d 条（共 %d 条）。' % (len(rows), added, updated, len(al)))
        return 0
    if sub == 'remove':
        if len(args) < 2 or not re.fullmatch(r'\d+', args[1]) or not 1 <= int(args[1]) <= len(al):
            raise Stop('要写 applied list 里的序号（1-%d）' % len(al))
        a = al.pop(int(args[1]) - 1)
        dump('applied.json', al)
        print('已删：%s / %s（剩 %d 条）' % (a['company'], a['job'], len(al)))
        return 0
    raise Stop('applied 后面只能是 list、add、sync、remove')


# ---------- find ----------
# 按公司+岗位或单岗位查找已保存结果清单（最多 3 个独立条件，绝不交叉拼接，不搜全站、不改记录）。
def _query_matches(q, r):
    qc, qj = (q.get('company') or '').strip(), (q.get('job') or '').strip()
    if qc:
        if not (norm(qc) in norm(r.get('company')) or co_eq(qc, r.get('company'))):
            return False
    if qj:
        if not (norm(qj) in norm(r.get('job')) or (job_key(qj) and job_key(qj) == job_key(r.get('job')))):
            return False
    return True


def _query_label(q):
    qc, qj = (q.get('company') or '').strip(), (q.get('job') or '').strip()
    return '%s + %s' % (qc, qj) if qc and qj else (qc or qj)


def cmd_find(args):
    fn, rest = _pop_opt(args, '--file')
    use_all, rest = _pop_opt(rest, '--all', needs_val=False)
    batch_fn, rest = _pop_opt(rest, '--batch')
    q_co, rest = _pop_opt(rest, '--company')
    q_job, rest = _pop_opt(rest, '--job')
    if rest:
        raise Stop('不认识的参数：' + ' '.join(rest))
    if batch_fn:
        if q_co or q_job:
            raise Stop('--batch 不能和 --company / --job 同时写')
        try:
            queries = json.load(open(batch_fn, encoding='utf-8')).get('queries')
        except (OSError, json.JSONDecodeError) as err:
            raise Stop('读取查找条件失败：' + str(err))
        if not isinstance(queries, list):
            raise Stop('条件文件里要有 queries 数组')
    else:
        queries = [dict({'company': q_co} if q_co else {}, **({'job': q_job} if q_job else {}))]
    if not queries or any(not isinstance(q, dict) or not ((q.get('company') or '').strip() or (q.get('job') or '').strip()) for q in queries):
        raise Stop('至少写一个条件（--company 或 --job，或 --batch 条件.json）')
    if len(queries) > 3:
        raise Stop('每批最多查 3 个条件（收到 %d 个），请分批查，不截断。' % len(queries))
    files = _result_files(fn, all_files=use_all)
    applied_idx = Index(load('applied.json', []))
    bl = load('blacklist.json', [])
    cfg = load('config.json', {})
    per_q = [0] * len(queries)
    hits, by_key = [], {}
    sources = []
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        stamp = os.path.basename(f)[:8]
        date_str = '%s-%s-%s' % (stamp[:4], stamp[4:6], stamp[6:8]) if stamp.isdigit() else stamp
        p = d.get('platform', '')
        why = d.get('why') or ''
        whole = why == '到底' or bool(re.fullmatch(r'超过\d+天', why))
        src_desc = '%s · %s（%s，%s）' % (PLATFORMS.get(p, p), d.get('tag') or '当前列表', date_str, '已翻完' if whole else '未翻完：' + (why or '未知'))
        sources.append(src_desc)
        for idx_row, r in enumerate(d.get('rows', []), 1):
            matched = [_query_label(q) for qi, q in enumerate(queries) if _query_matches(q, r)]
            if not matched:
                continue
            for qi, q in enumerate(queries):
                if _query_matches(q, r):
                    per_q[qi] += 1
            k = (p, r.get('id') or (co_norm(r.get('company')), job_norm(r.get('job'))))
            if k in by_key:
                for m in matched:
                    if m not in by_key[k]['matched']:
                        by_key[k]['matched'].append(m)
                continue
            flags = []
            if applied_idx.find(p, r):
                flags.append('已投')
            for b in bl:
                if co_eq(b.get('company'), r.get('company')) and (cfg.get('mode') == 'company' or (cfg.get('mode') == 'ask' and not b.get('job')) or (b.get('job') and job_key(b['job']) == job_key(r.get('job')))):
                    flags.append('已拉黑')
                    break
            item = dict(r, seq=idx_row, source=src_desc, matched=matched, flags=flags)
            by_key[k] = item
            hits.append(item)
    print('查找来源：%s' % '；'.join(sources))
    for q, n in zip(queries, per_q):
        print('条件「%s」：%s' % (_query_label(q), '%d 条匹配' % n if n else '0 匹配（没找到）'))
    for item in hits:
        mark = (' [' + '、'.join(item['flags']) + ']') if item['flags'] else ''
        print('- #%d %s / %s | %s | %s | %s | 来源：%s | 命中：%s%s' % (
            item['seq'], item['company'], item['job'], item.get('salary') or '—', item.get('location') or '—',
            item.get('link') or '—', item['source'], '、'.join(item['matched']), mark))
    return 0


# ---------- seen ----------
# 看过的记录：save 时把列给使用者的岗位记下（平台、编号、公司、岗位），下次扫描不再列。
# 被黑名单、关键词、投过拦下的不记。
def cmd_seen(args):
    seen = load('seen.json', [])
    if not args:
        n = ['%s %d 条' % (PLATFORMS[p], sum(1 for s in seen if s.get('platform') == p)) for p in PLATFORMS]
        print('看过的记录：共 %d 条（%s）%s' % (len(seen), '，'.join(n), '，最早一条记于 ' + min(s['date'] for s in seen) if seen else ''))
        return 0
    if args[0] == 'clear':
        if seen:
            dump('seen.bak.json', seen)
        dump('seen.json', [])
        print('已清空看过的记录（原有 %d 条%s）。下次扫描，符合条件的岗位会全部重新列出。'
              '已经开着的列表页要先 inject，再执行 inject_平台_cfg.js（页面里存着清空以前的看过记录）。'
              % (len(seen), '，备份在 ' + path('seen.bak.json') if seen else ''))
        return 0
    raise Stop('seen 后面只能不写（看有多少条）或写 clear（清空）')


def on_verify(cfg):
    return cfg.get('on_verify') if cfg.get('on_verify') in VERIFY else 'skip'


def refresh_mode(cfg):
    return cfg.get('refresh') if cfg.get('refresh') in REFRESH else 'latest'


def freq_cfg(cfg):
    v = cfg.get('freq')
    if v == 'off':
        return None
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) for x in v) and v[0] >= 1 and v[1] >= 2:
        return list(v)
    return list(FREQ_DEFAULT)


def boss_freq_cfg(cfg):
    v = cfg.get('boss_freq')
    if v == 'off':
        return None
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) for x in v) and v[0] >= 1 and v[1] >= 2:
        return list(v)
    return list(BOSS_FREQ_DEFAULT)


def rename_freq_cfg(cfg):
    v = cfg.get('rename_freq')
    if v == 'off':
        return None
    if (isinstance(v, list) and len(v) == 3 and isinstance(v[0], int) and isinstance(v[1], int)
            and v[0] >= 1 and v[1] >= 2 and v[2] in ('skip', 'remind')):
        return list(v)
    return list(RENAME_FREQ_DEFAULT)


def seen_change_cfg(cfg):
    return cfg.get('seen_change') if cfg.get('seen_change') in SEEN_CHANGE else 'on'


def reappear_days(cfg):
    v = cfg.get('reappear')
    if v == 'off':
        return None
    if isinstance(v, int) and v >= 1:
        return v
    return REAPPEAR_DEFAULT


def boss_active(cfg):
    return cfg.get('boss_active') if cfg.get('boss_active') in BOSS_ACTIVE else 'week'


def boss_rest(cfg):
    return cfg.get('boss_rest') if cfg.get('boss_rest') in BOSS_REST else 'ask'


# ---------- task ----------
# 任务记录：使用者一次交代的几件事，每件是一个平台的一个标签（标签空 = 当前列表），按交代的顺序做。
# 每件做完立即更新（save 自动记）。额度用完、对话断了，说「继续」就 task resume，从第一件没做完的接着做。
STATUS = {'todo': '没开始', 'done': '做完', 'unfinished': '没做完'}
ALL = '*'  # 这个平台的全部标签：轮到它时读页面上的标签名，task tags 换成一件件
ALL_WORDS = ('全部', '全部标签', '*')
# 没登录：不管安全验证选的是哪种，都全部停下，不做后面的；使用者说登录好了，先核实再接着做
LOGIN_STOP = ('全部停下，后面几件也先不做。请使用者在 Chrome 里自己登录%s（不替使用者登录），登录好了说一声。'
              '使用者说登录好了：重新打开列表页、装好脚本，执行 window.__sLogin()，返回 ok 才 task resume 接着做；'
              '还是「没登录」就照实告诉使用者，继续等。')
LOGIN_CHECK = '（这件上次是没登录停下的：先核实已登录，列表页执行 window.__sLogin() 返回 ok 再扫；不是 ok 就停下告诉使用者）'


def _norm_search_tag(tag):
    m = re.match(r'^(?:搜|搜索|search)[:：]\s*(.*)$', tag.strip(), re.I)
    if not m:
        return None
    kw = m.group(1).strip()
    if not kw:
        raise Stop('搜索词不能为空：写成 boss:搜:关键词、zhilian:搜:关键词 或 两边:搜:关键词')
    if any(c in kw for c in '|@=;&?'):
        raise Stop('搜索词里不能带 | @ = ; & ? 这些符号')
    return '搜:' + kw


def parse_task(s, first=None):
    """「boss」「zhilian:标签」「boss:全部」「boss:搜:词」「两边」「两边:搜:词」→ [(平台, 标签)]。
    「两边」（「开始」「两边都扫」）= 两边全部标签，按使用者选的先扫平台排，没选就停下先问。"""
    p, _, tag = s.replace('：', ':').partition(':')
    p, tag = p.strip().lower(), tag.strip()
    search_tag = _norm_search_tag(tag) if tag else None
    if p in ('两边', 'both', '开始', '全部开始'):
        if tag and not search_tag:
            raise Stop('「两边」后面不能带标签，要分开写：boss:标签 zhilian:标签（按关键词搜请写：两边:搜:关键词）')
        if first not in PLATFORMS:
            raise Stop(ASK_FIRST)
        want = search_tag or ALL
        return [(first, want), ('zhilian' if first == 'boss' else 'boss', want)]
    if p not in PLATFORM_ALIAS:
        raise Stop('任务的平台只能是 boss、zhilian 或「两边」，收到：' + s)
    return [(PLATFORM_ALIAS[p], search_tag if search_tag else (ALL if tag in ALL_WORDS else tag))]


def task_label(t):
    tag = t['tag']
    if tag == ALL:
        label = '全部标签'
    elif tag.startswith('搜:'):
        label = '搜索「%s」' % tag[2:]
    else:
        label = tag or '当前列表'
    return '%s %s' % (PLATFORMS[t['platform']], label)


def all_hint(items, k):
    """轮到「全部标签」那件时，先读标签名换成一件件。"""
    if k is None or items[k]['tag'] != ALL:
        return ''
    return ('（先打开%s列表页、装好脚本，执行 window.__sTags() 读出标签名，再 python3 jobscan.py task tags %d 标签1 标签2 …，'
            '按页面上的顺序写）' % (PLATFORMS[items[k]['platform']], k + 1))


def next_todo(items):
    return next((i for i, t in enumerate(items) if t['status'] == 'todo'), None)


def task_after(items):
    """一件做完或没做完之后，说下一件做什么；这一轮都过了一遍，就说做完几件、没做完的卡在哪。"""
    k = next_todo(items)
    if k is not None:
        return '下一件：第 %d 件 %s%s' % (k + 1, task_label(items[k]), all_hint(items, k))
    left = ['第 %d 件 %s：%s' % (i + 1, task_label(t), t.get('why') or '没做完') for i, t in enumerate(items) if t['status'] != 'done']
    ask = ''
    if not left and any(t.get('from_all') for t in items) and load('config.json', {}).get('start') not in START:
        ask = '\n' + ASK_START
    return '这次交代的 %d 件都过了一遍：做完 %d 件%s。可以给总结果了。%s' % (
        len(items), len(items) - len(left), '，没做完 %d 件（%s）' % (len(left), '；'.join(left)) if left else '', ask)


def show_tasks(items):
    if not items:
        print('没有任务记录：使用者还没交代过要扫什么')
        return
    for i, t in enumerate(items, 1):
        print('%d. %s：%s%s%s' % (i, task_label(t), STATUS[t['status']], '（%s）' % t['why'] if t.get('why') else '',
                                 '  结果：' + t['result'] if t.get('result') else ''))


def task_saved(platform, tag, why, result):
    """save 之后更新任务记录：找第一件同平台同标签、还没做完的，翻完记做完，没翻完记没做完。"""
    prog = load('progress.json', {})
    items = prog.get('items', [])
    for i, t in enumerate(items):
        if t['status'] != 'done' and t['platform'] == platform and (t['tag'] or '当前列表') == tag:
            whole = why == '到底' or re.fullmatch(r'超过\d+天', why)
            t.update(status='done' if whole else 'unfinished', why='' if whole else why, result=result)
            dump('progress.json', prog)
            if why == '没登录':
                return '任务记录：第 %d 件 %s 没做完（没登录）。%s' % (i + 1, task_label(t), LOGIN_STOP % PLATFORMS[platform])
            return '任务记录：第 %d 件 %s %s。%s' % (i + 1, task_label(t), '做完' if whole else '没做完（%s）' % why, task_after(items))
    return ''


def cmd_task(args):
    prog = load('progress.json', {})
    items = prog.get('items', [])
    sub = args[0] if args else 'show'
    if sub == 'show':
        show_tasks(items)
        return 0
    if sub == 'set':
        first = load('config.json', {}).get('first')
        new = [x for a in args[1:] for x in parse_task(a, first)]
        if not new:
            raise Stop('要写任务：task set boss:推荐 zhilian（「两边」按 config --first 选的平台先扫）')
        left = [task_label(t) for t in items if t['status'] != 'done']
        prog = {'set': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
                'items': [{'platform': p, 'tag': tag, 'status': 'todo', 'why': '', 'result': ''} for p, tag in new]}
        dump('progress.json', prog)
        if left:
            print('注意：上次的任务还有 %d 件没做完（%s），已换成这次交代的。' % (len(left), '、'.join(left)))
        show_tasks(prog['items'])
        print('先做：第 1 件 ' + task_label(prog['items'][0]) + all_hint(prog['items'], 0))
        return 0
    if sub == 'resume':
        for t in items:
            if t['status'] == 'unfinished':
                t['status'] = 'todo'
                t['why'] = '上次没做完：' + t['why'] if t.get('why') and not t['why'].startswith('上次没做完') else t.get('why', '')
        k = next_todo(items)
        if k is None:
            print('没有未完成的任务：%s' % ('上次交代的 %d 件都做完了' % len(items) if items else '还没交代过任务'))
            pend_batches = _review_pending_batches()
            if pend_batches:
                pend_n = sum(sum(1 for x in b.get('items', []) if x.get('status') == 'pending') for b in pend_batches)
                srcs = [os.path.basename(b.get('result', '')) for b in pend_batches[:3] if b.get('result')]
                print('另外还有 %d 条已扫出的岗位待精炼复核（来自 %s），执行 python3 jobscan.py review next 继续复核。'
                      % (pend_n, '、'.join(srcs) or '最近扫描'))
            return 0
        dump('progress.json', prog)
        show_tasks(items)
        print('从第 %d 件接着做：%s（做到一半断掉的标签从头重翻，已经列过的岗位记为看过，不会再列）%s%s' % (
            k + 1, task_label(items[k]), all_hint(items, k), LOGIN_CHECK if '没登录' in (items[k].get('why') or '') else ''))
        return 0
    if sub == 'tags':
        if len(args) < 2 or not re.fullmatch(r'\d+', args[1]) or not 1 <= int(args[1]) <= len(items):
            raise Stop('要写任务序号（1-%d，看 python3 jobscan.py task）' % len(items))
        n = int(args[1]) - 1
        if items[n]['tag'] != ALL or items[n]['status'] == 'done':
            raise Stop('第 %d 件是 %s，不是没做的「全部标签」，不用换' % (n + 1, task_label(items[n])))
        tags = []
        for a in args[2:]:
            a = a.strip()
            if a and a not in tags:
                tags.append(a)
        if not tags:
            raise Stop('一个标签也没写。页面上读不到标签，多半是还没设求职期望：task fail %d 没设求职期望，请使用者先去平台设好' % (n + 1))
        p = items[n]['platform']
        items[n:n + 1] = [{'platform': p, 'tag': x, 'status': 'todo', 'why': '', 'result': '', 'from_all': True} for x in tags]
        dump('progress.json', prog)
        show_tasks(items)
        print('%s 全部标签换成了 %d 件：%s。下一件：第 %d 件 %s' % (PLATFORMS[p], len(tags), '、'.join(tags), n + 1, task_label(items[n])))
        return 0
    if sub == 'login':
        if len(args) < 2 or not re.fullmatch(r'\d+', args[1]) or not 1 <= int(args[1]) <= len(items):
            raise Stop('要写任务序号（1-%d，看 python3 jobscan.py task）' % len(items))
        n = int(args[1]) - 1
        items[n].update(status='unfinished', why='没登录')
        dump('progress.json', prog)
        print('第 %d 件 %s 记为没做完（%s没登录）。%s' % (n + 1, task_label(items[n]), PLATFORMS[items[n]['platform']],
                                                 LOGIN_STOP % PLATFORMS[items[n]['platform']]))
        return 0
    if sub in ('done', 'fail', 'verify'):
        if len(args) < 2 or not re.fullmatch(r'\d+', args[1]) or not 1 <= int(args[1]) <= len(items):
            raise Stop('要写任务序号（1-%d，看 python3 jobscan.py task）' % len(items))
        n = int(args[1]) - 1
        t = items[n]
        if sub == 'done':
            t.update(status='done', why='')
            msg = '第 %d 件 %s 记为做完。' % (n + 1, task_label(t))
        elif sub == 'fail':
            why = ' '.join(args[2:]).strip()
            if not why:
                raise Stop('要写没做完的原因：task fail 序号 原因')
            t.update(status='unfinished', why=why)
            msg = '第 %d 件 %s 记为没做完（%s）。' % (n + 1, task_label(t), why)
        else:
            t.update(status='unfinished', why='碰到安全验证')
            msg = '第 %d 件 %s 记为没做完（碰到安全验证）。不替使用者过验证。' % (n + 1, task_label(t))
            if on_verify(load('config.json', {})) == 'stop':
                dump('progress.json', prog)  # 后面几件保持「没开始」，说「继续」时从这一件接着做
                print(msg + '按设置全部停下：请使用者在浏览器里完成验证，处理好后说「继续」。')
                return 0
            skipped = []
            for i, u in enumerate(items):
                if u['status'] == 'todo' and u['platform'] == t['platform']:
                    u.update(status='unfinished', why='%s碰到安全验证，先跳过' % PLATFORMS[t['platform']])
                    skipped.append(str(i + 1))
            msg += '按设置先跳过 %s%s，做下一件。' % (PLATFORMS[t['platform']], '（第 %s 件也先不做）' % '、'.join(skipped) if skipped else '')
        dump('progress.json', prog)
        print(msg + task_after(items))
        return 0
    raise Stop('task 后面只能是 set、resume、tags、done、fail、verify、login，或不写（看任务记录）')


# ---------- inject ----------
def code_src(platform):
    parts = []
    for name in ('common.js', platform + '.js'):
        with open(os.path.join(HERE, 'page', name), encoding='utf-8') as f:
            parts.append(f.read())
    return '\n'.join(parts)


def short_hash(s):
    return hashlib.sha1(s.encode('utf-8')).hexdigest()[:6]


# 看过的岗位编号交给页面先跳过，取结果时少取一半左右。编号原样太长（上千条就是几万字），每条压成 7 个字符的短码：
# 两遍 FNV-1a 拼成 42 位，几千条里新岗位撞上旧短码的机会约为几亿分之一。和 page/common.js 的 __sCode 算法一样（用例两边对照）。
B64 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_'


def fnv(s, h=2166136261):
    b = s.encode('utf-16-le')  # 和 JS 的 charCodeAt 一样按 UTF-16 码元算
    for i in range(0, len(b), 2):
        h = ((h ^ (b[i] | b[i + 1] << 8)) * 16777619) & 0xFFFFFFFF
    return h


def seen_code(jid):
    s = str(jid)
    v = fnv(s) * 1024 + (fnv('#' + s) & 1023)
    out = ''
    for _ in range(7):
        out = B64[v % 64] + out
        v //= 64
    return out


def _parse_day(s):
    m = re.match(r'(\d{4})-(\d{1,2})-(\d{1,2})', str(s or '').strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _norm_pub_ts(s):
    """把发布/刷新时间规范为 YYYY-MM-DD HH:MM（只有日期时为 YYYY-MM-DD）。"""
    m = re.match(r'(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T_](\d{1,2}):(\d{2}))?', str(s or '').strip())
    if not m:
        return ''
    try:
        d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return ''
    if m.group(4) is not None:
        hh, mm = int(m.group(4)), int(m.group(5))
        if 0 <= hh <= 23 and 0 <= mm <= 59:
            return '%s %02d:%02d' % (d.isoformat(), hh, mm)
    return d.isoformat()


def _merge_publishes(existing, new_list):
    """合并智联发布/刷新时间戳，同一日历日已有 HH:MM 时丢掉无时刻裸日期，去重升序。"""
    normed = set()
    for x in list(existing or []) + list(new_list or []):
        t = _norm_pub_ts(x)
        if t:
            normed.add(t)
    dated_with_time = {t[:10] for t in normed if len(t) > 10}
    return sorted(t for t in normed if len(t) > 10 or t not in dated_with_time)


def _last_seen_str(e):
    return str(e.get('last_seen') or e.get('date') or '').strip()[:10]


def _is_reappear_stale(e, reappear, today=None):
    if reappear is None:
        return False
    d = _parse_day(_last_seen_str(e))
    if not d:
        return False
    return ((today or datetime.date.today()) - d).days >= reappear


def _recent_refreshes(entries, cur_pub, win_days):
    """在匹配到的智联记录与本次刷新时间里，统计最近 win_days 天内的独立刷新时间戳。"""
    all_ts = []
    for e in entries:
        if e.get('platform') == 'zhilian':
            all_ts.extend(e.get('publishes') or [])
    cur_norm = _norm_pub_ts(cur_pub)
    if cur_norm:
        all_ts.append(cur_norm)
    merged = _merge_publishes([], all_ts)
    cur_day = _parse_day(cur_norm)
    today = datetime.date.today()
    ref_day = max(today, cur_day) if cur_day else today
    return [t for t in merged if (lambda d: d and 0 <= (ref_day - d).days <= win_days)(_parse_day(t))]


def _boss_attr_norm(s):
    return re.sub(r'\s+', '', str(s or '')).lower()


def _same_boss_hr_salary(a, b):
    """判断两条 Boss 记录的 HR 与薪资结构是否一致（空白忽略、大小写归一；须至少一项非空）。"""
    ha, hb = _boss_attr_norm(a.get('hr')), _boss_attr_norm(b.get('hr'))
    sa, sb = _boss_attr_norm(a.get('salary')), _boss_attr_norm(b.get('salary'))
    if not (hb or sb):
        return False
    return ha == hb and sa == sb


def _recent_boss_swaps(entries, r, win_days):
    """统计最近 win_days 天内同公司同岗位、且 HR 与薪资未变的 Boss 不同编号记录（含本次新号）。"""
    today = datetime.date.today()
    by_id, known_ids = {}, set()
    for e in entries:
        if e.get('platform') != 'boss' or not e.get('id'):
            continue
        known_ids.add(e['id'])
        d = _parse_day(e.get('date'))
        if not d or not (0 <= (today - d).days <= win_days):
            continue
        if _same_boss_hr_salary(e, r):
            ds = d.isoformat()
            eid = e['id']
            if eid not in by_id or ds < by_id[eid]:
                by_id[eid] = ds
    cur_id = r.get('id')
    if cur_id and cur_id not in known_ids and (_boss_attr_norm(r.get('hr')) or _boss_attr_norm(r.get('salary'))):
        by_id[cur_id] = today.isoformat()
    return sorted((ds, eid) for eid, ds in by_id.items())


CHANGE_KEYS = ('hr', 'salary', 'exp', 'degree')


def _seen_change_info(platform, matches, r):
    """同平台同公司同岗位重发时，对比最近一条已存记录的 hr/salary/exp/degree；有变动返回详情，未变或缺字段返回 None。"""
    same_plat = [e for e in matches if e.get('platform') == platform]
    if not same_plat:
        return None
    _, prev = max(enumerate(same_plat), key=lambda pair: (_last_seen_str(pair[1]), pair[1].get('date') or '', pair[0]))
    labels = dict(CMP)
    diffs = []
    for k in CHANGE_KEYS:
        old_v, new_v = str(prev.get(k) or '').strip(), str(r.get(k) or '').strip()
        if not old_v or not new_v:
            continue
        if _boss_attr_norm(old_v) != _boss_attr_norm(new_v):
            diffs.append('%s：%s → %s' % (labels[k], old_v[:30], new_v[:30]))
    if not diffs:
        return None
    return {'prev_date': _last_seen_str(prev) or prev.get('date') or '', 'diff': '；'.join(diffs)}


def _active_seen(entries, platform, cfg):
    """返回该平台仍在静默期内（未满久别重逢天数）的看过记录。"""
    reappear = reappear_days(cfg)
    today = datetime.date.today()
    return [e for e in entries if e.get('platform') == platform and e.get('id') and not _is_reappear_stale(e, reappear, today)]


def seen_codes(platform, cfg=None):
    """这个平台还在静默期内的看过编号短码，按记下的先后、去重；连续未见已满久别重逢天数的不跳过。"""
    cfg_now = cfg if cfg is not None else load('config.json', {})
    out, have = [], set()
    for e in _active_seen(load('seen.json', []), platform, cfg_now):
        c = seen_code(e['id'])
        if c not in have:
            have.add(c)
            out.append(c)
    return out


def page_cfg(platform):
    cfg = need_config()
    bl = load('blacklist.json', [])
    bad = jobless(cfg, bl)
    if bad:
        raise Stop('拦法是只拦这一个岗位，黑名单第 %s 条没写岗位。先问使用者补岗位还是删掉，处理完再 inject。' % '、'.join(map(str, bad)))
    out = {'platform': platform, 'days': cfg['days'], 'mode': cfg['mode'],
           'blacklist': [{'company': b['company'], 'job': b.get('job', '')} for b in bl],
           'keywords': list(cfg.get('keywords') or []),
           'tag_keywords': {k: list(v) for k, v in (cfg.get('tag_keywords') or {}).items() if v},
           'aliases': [list(g) for g in (cfg.get('aliases') or [])],
           'refresh': refresh_mode(cfg), 'old': cfg.get('old') or None}
    out['cfgv'] = short_hash(json.dumps(out, ensure_ascii=False, sort_keys=True))
    out['code'] = short_hash(code_src(platform))
    # 看过的记录不算进配置号：每次 save 都会变，页面上的旧一点只是少跳过几条，save 照样再筛；清空过的由 save 核对 seenv 拦下
    codes = seen_codes(platform, cfg)
    out.update(seen=''.join(codes), seenn=len(codes), seenv=short_hash(''.join(codes)))
    return out


LOADER = ("(function(){var s=localStorage.getItem('__jss_src'),c=localStorage.getItem('__jss_cfg');"
          "if(!s||!c)return 'no-cache 贴完整注入文件';(0,eval)(s);return window.__sInit(JSON.parse(c));})()")


def cmd_inject(args):
    if not args or args[0] not in PLATFORMS:
        raise Stop('要写平台：inject boss 或 inject zhilian')
    p = args[0]
    cfg, full, small = write_inject(p)
    print('页面应返回：ready 代码%s 配置%s 看过%d条' % (cfg['code'], cfg['cfgv'], cfg['seenn']))
    print('第一步先在页面执行这一行（用上次存在页面里的脚本）：')
    print(LOADER)
    print('返回的代码号不对，或者是 no-cache → 贴完整文件：%s（%d 字）' % (path('inject_%s.js' % p), len(full)))
    print('只有配置号或看过条数不对 → 贴小文件：%s（%d 字）' % (path('inject_%s_cfg.js' % p), len(small)))
    return 0


def write_inject(p):
    """生成两个注入文件：完整的（代码+配置）和只换配置的。返回 (配置, 完整文件, 小文件)。"""
    cfg = page_cfg(p)
    # 贴进页面的版本去掉整行注释，省额度（行尾注释和代码不动）
    src = '\n'.join(l for l in code_src(p).split('\n') if l.strip() and not l.lstrip().startswith('//'))
    j = json.dumps(cfg, ensure_ascii=False)
    full = ('// jobscan.py inject 生成，别手改。代码 %s 配置 %s\n'
            "(function(){var SRC=%s;var CFG=%s;try{localStorage.setItem('__jss_src',SRC);"
            "localStorage.setItem('__jss_cfg',JSON.stringify(CFG));}catch(e){}(0,eval)(SRC);return window.__sInit(CFG);})()\n"
            % (cfg['code'], cfg['cfgv'], json.dumps(src, ensure_ascii=False), j))
    small = ('// jobscan.py inject 生成，只换配置。配置 %s\n'
             "(function(){var CFG=%s;try{localStorage.setItem('__jss_cfg',JSON.stringify(CFG));}catch(e){}"
             "return window.__sInit?window.__sInit(CFG):'not-ready 先贴完整注入文件';})()\n" % (cfg['cfgv'], j))
    os.makedirs(data_dir(), exist_ok=True)
    for name, text in (('inject_%s.js' % p, full), ('inject_%s_cfg.js' % p, small)):
        with open(path(name), 'w', encoding='utf-8') as f:
            f.write(text)
    return cfg, full, small


# ---------- save ----------
H_FIELDS = ['platform', 'tag', 'why', 'sort', 'days', 'mode', 'total', 'kept', 'blocked', 'old', 'unknown', 'stale', 'kw', 'kwd',
            'seen', 'seenn', 'seenv', 'code', 'cfgv', 'time', 'part', 'parts']


def parse_parts(text):
    """把 get_page_text 的文字切回各段。返回 {段号: (头, 行列表)}。"""
    segs = [s.strip() for s in text.split('@@')[1:]]
    parts, cur = {}, None
    for s in segs:
        f = [x.strip() for x in s.split('|')]
        if f[0] == 'H':
            if len(f) != len(H_FIELDS) + 1:
                raise Stop('头行格式不对：页面上的脚本可能是旧版（重新 inject，贴完整文件，再跑一遍），或者取的不是本工具的结果')
            cur = dict(zip(H_FIELDS, f[1:]))
            cur['_rows'] = []
            cur['_seen'] = []
            cur['_nlines'] = 0
        elif f[0] in ('R', 'B'):
            if cur is None or len(f) != (13 if f[0] == 'R' else 8):
                raise Stop('结果行格式不对：' + s[:60])
            cur['_rows'].append(f)
            cur['_nlines'] += 1
        elif f[0] == 'S':
            if cur is None or len(f) < 2:
                raise Stop('看过心跳行格式不对：' + s[:60])
            for tok in f[1].split(','):
                tok = tok.strip()
                if not tok:
                    continue
                code, _, ts = tok.partition('~')
                if code:
                    cur['_seen'].append((code, ts.replace('_', ' ')))
            cur['_nlines'] += 1
        elif f[0] == 'E':
            m = re.match(r'E\|(\d+)\|(\d+)\|(\d+)', s)  # 后面可能跟着下一个文件开头的标题、网址
            if cur is None or not m:
                raise Stop('结尾行格式不对')
            f = ['E'] + list(m.groups())
            if f[1] != cur['part'] or f[2] != cur['parts'] or int(f[3]) != cur['_nlines']:
                raise Stop('第 %s 段没取全（应有 %s 行，取到 %d 行）。重新 __sShow(%d) 再 get_page_text。'
                           % (cur['part'], f[3], cur['_nlines'], int(cur['part']) - 1))
            parts[int(cur['part'])] = cur
            cur = None
    if cur is not None:
        raise Stop('第 %s 段没有结尾行，没取全。重新 __sShow(%d) 再 get_page_text。' % (cur['part'], int(cur['part']) - 1))
    return parts


def cmd_save(args):
    if len(args) < 2 or args[0] not in PLATFORMS:
        raise Stop('用法：save boss|zhilian 文件 [文件…]')
    p = args[0]
    text = ''
    for fn in args[1:]:
        with open(fn, encoding='utf-8') as f:
            text += '\n' + f.read()
    parts = parse_parts(text)
    if not parts:
        raise Stop('文件里没有扫描结果（找不到 @@H 开头的行）')
    head = parts[min(parts)]
    n = int(head['parts'])
    miss = [k for k in range(1, n + 1) if k not in parts]
    if miss:
        raise Stop('一共 %d 段，还缺第 %s 段：页面执行 __sShow(段号-1) 再 get_page_text' % (n, '、'.join(map(str, miss))))
    if head['platform'] != p:
        raise Stop('这是 %s 的结果，不是 %s 的' % (head['platform'], p))
    want = page_cfg(p)
    if head['code'] != want['code']:
        raise Stop('页面上的脚本是旧版（代码 %s，现在是 %s）：重新 inject，贴完整文件，再跑一遍' % (head['code'], want['code']))
    if head['cfgv'] != want['cfgv']:
        raise Stop('页面用的配置是旧的（配置 %s，现在是 %s，黑名单或天数改过）：贴 %s，'
                   '页面会按新配置重判，再 __sShow() 取一次' % (head['cfgv'], want['cfgv'], path('inject_%s_cfg.js' % p)))
    old = saved_before(p, head['time'])
    if old:
        raise Stop('这次扫描已经存过了：%s。看结果直接读这个文件；要重新扫，就对这个标签重跑 __sRun。'
                   '（同一次扫描不存第二遍：第一遍已把列出的岗位记为看过，再存会全被当成看过的跳过）' % old)
    # 页面按它手里的看过记录先跳过了一些。那份记录只能比现在的少（之后又记了新的），不能是清空或改过以前的，不然会漏列
    codes, n = seen_codes(p), int(head['seenn'] or 0)
    if int(head['seen']) and (n > len(codes) or short_hash(''.join(codes[:n])) != head['seenv']):
        raise Stop('页面用的看过记录和现在的对不上（看过的记录清空或改过）：先 python3 jobscan.py inject %s，'
                   '页面执行 %s（页面会按新记录重判已读到的），再从 __sShow() 第 1 段重新取' % (p, path('inject_%s_cfg.js' % p)))
    page_rows, blocked, seen_hits = [], [], []
    for k in sorted(parts):
        seen_hits.extend(parts[k].get('_seen') or [])
        for f in parts[k]['_rows']:
            r = {'id': f[1], 'company': f[2], 'job': f[3], 'salary': f[4], 'published': f[5], 'location': f[6],
                 'link': LINK[p].format(f[1])}
            if f[0] == 'R':
                r.update(exp=f[7], degree=f[8], hr=f[9], skills=f[10], desc=f[11], note=f[12])
                page_rows.append(r)
            else:
                r['hit'] = f[7]
                blocked.append(r)
    if len(page_rows) != int(head['kept']) or len(blocked) != int(head['blocked']):
        raise Stop('行数和头行对不上（留下 %d/%s，黑名单 %d/%s），重新取' % (len(page_rows), head['kept'], len(blocked), head['blocked']))
    cfg_now = load('config.json', {})
    meta = {k: head[k] for k in H_FIELDS if k not in ('part', 'parts', 'seenn', 'seenv')}
    meta['days'] = int(head['days'])
    for k in ('total', 'blocked', 'old', 'unknown', 'stale', 'kw'):
        meta[k] = int(head[k])
    meta['kwd'] = parse_kwd(head['kwd'])
    meta['refresh'], meta['oldr'] = want['refresh'], want['old']
    meta['freqr'] = freq_cfg(cfg_now) if p == 'zhilian' else None
    meta['boss_freqr'] = boss_freq_cfg(cfg_now) if p == 'boss' else None
    meta['rename_freqr'] = rename_freq_cfg(cfg_now)
    meta['reappear_days'] = reappear_days(cfg_now)
    # 这个平台还没有看过的记录（第一次扫，或清空过）：一个标签就会列出几百条，报告按岗位名归类给个数
    seen_data = [dict(e) for e in load('seen.json', [])]
    meta['first'] = not any(e.get('platform') == p for e in seen_data)
    _apply_seen_hits(p, seen_data, seen_hits, cfg_now)
    rows, skipped = sift(p, page_rows, seen_data)
    meta['kept'] = len(rows)
    meta['reappeared'] = sum(1 for r in rows if r.get('reappeared'))
    meta['changed'] = sum(1 for r in rows if r.get('changed'))
    meta['rename_warn'] = sum(1 for r in rows if r.get('rename_warn'))
    meta['familiar'] = find_familiar(p, rows, seen_data)
    meta['near'] = find_near(p, rows)
    meta['jd_sim'] = find_jd_similar(p, rows)
    meta['watch'] = find_watch(rows, cfg_now)
    for why, k in (('投过', 'applied'), ('看过', 'seen'), ('重复', 'dup'), ('高频刷新', 'freq')):
        meta[k] = sum(1 for r in skipped if r['why'] == why)
    meta['boss_freq'] = sum(1 for r in skipped if r['why'] == '高频换号')
    meta['rename_freq'] = sum(1 for r in skipped if r['why'] == '反复换名')
    meta['seen'] += int(head['seen'])  # 页面按编号先跳过的看过的
    if meta['first'] and len(rows) > LIST_MAX:
        meta['groups'] = title_groups(rows)
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    tag = re.sub(r'[\\/:*?"<>|\s]+', '_', head['tag'])[:30] or '列表'
    base = path('results', '%s_%s_%s' % (stamp, p, tag))
    k = 1
    while os.path.exists(base + '.json'):
        k += 1
        base = path('results', '%s_%s_%s-%d' % (stamp, p, tag, k))
    os.makedirs(path('results'), exist_ok=True)
    with open(base + '.json', 'w', encoding='utf-8') as f:
        json.dump(dict(meta, rows=rows, blocked=blocked, skipped=skipped), f, ensure_ascii=False, indent=1)
    with open(base + '.md', 'w', encoding='utf-8') as f:
        f.write(render_md(meta, rows, blocked, skipped))
    remember_seen(p, rows, [r for r in skipped if r['why'] == '看过'], seen_hits=seen_hits,
                  freq_hits=[r for r in skipped if r['why'] == '高频刷新'])
    _remember_boss_swaps(p, [r for r in skipped if r['why'] == '高频换号'])
    _remember_rename_skips(p, [r for r in skipped if r['why'] == '反复换名'])
    print(summary(meta))
    if meta.get('groups'):
        print(groups_text(meta['groups'], len(rows)))
    gone = drop_page_files(args[1:])
    if gone:
        print('读过的页面文字文件已删（%d 个），下一个标签照样存 page_%s_1.txt' % (gone, p))
    cfg, _, small = write_inject(p)
    print('看过的记录更新了（%s共 %d 条）。接着扫%s的下一个标签前，页面先执行 %s（%d 字），返回「看过%d条」再开扫'
          % (PLATFORMS[p], cfg['seenn'], PLATFORMS[p], path('inject_%s_cfg.js' % p), len(small), cfg['seenn']))
    print('结果文件：' + base + '.md')
    _review_register(p, head['tag'], base + '.md', rows)
    note = task_saved(p, head['tag'], head['why'], base + '.md')
    if note:
        print(note)
    return 0


def drop_page_files(files):
    """save 成功后删掉读过的页面文字文件（只删 data/ 里 page_ 开头的）：下一个标签还存同样的名字，Claude 的 Write 不能覆盖没读过的旧文件。"""
    n = 0
    for fn in files:
        if os.path.basename(fn).startswith('page_') and os.path.dirname(os.path.realpath(fn)) == os.path.realpath(data_dir()):
            os.remove(fn)
            n += 1
    return n


# 报告里一次最多列多少条；第一次扫超过这么多，按岗位名归类给个数
LIST_MAX = 40


def title_groups(rows, top=15):
    """按岗位名归类（整理后一样的算一类，名字用第一次出现的写法），条数多的在前。返回 [(岗位名, 条数)]，最后一项可能是 ('其他', 条数)。"""
    by = {}
    for r in rows:
        k = job_norm(r['job']) or r['job']
        name, n = by.get(k, (r['job'], 0))
        by[k] = (name, n + 1)
    g = sorted(by.values(), key=lambda x: -x[1])
    rest = sum(n for _, n in g[top:])
    return g[:top] + ([('其他', rest)] if rest else [])


def groups_text(groups, total):
    return ('这个平台的看过记录原来是空的（第一次扫，或清空过），所以列得多；以后只列新冒出来的。'
            '按岗位名归类（共 %d 条）：%s' % (total, '、'.join('%s %d 条' % g for g in groups)))


def saved_before(platform, when):
    """同一次扫描（页面头行里的开始时间）存过没有，存过就返回那份 md。"""
    for f in glob.glob(path('results', '*.json')):
        with open(f, encoding='utf-8') as fh:
            d = json.load(fh)
        if when and d.get('platform') == platform and d.get('time') == when:
            return f[:-5] + '.md'
    return None


def parse_kwd(s):
    """头行里的按词计数「词:条数,词:条数」。"""
    out = {}
    for x in filter(None, s.split(',')):
        w, _, n = x.rpartition(':')
        if not w or not n.isdigit():
            raise Stop('头行里关键词的计数格式不对：' + s)
        out[w] = int(n)
    return out


def _parse_pub_dt(s):
    m = re.match(r'(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?', str(s or '').strip())
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    hh, mm, ss = int(m.group(4) or 0), int(m.group(5) or 0), int(m.group(6) or 0)
    try:
        return datetime.datetime(y, mo, d, hh, mm, ss)
    except ValueError:
        return None


def _row_refresh_ts(platform, r):
    """取本条在智联列表中的有效刷新时间（按首次发布回退时不把首次发布当成新刷新）。"""
    if platform != 'zhilian' or '按首次发布' in (r.get('note') or ''):
        return ''
    return _norm_pub_ts(r.get('published'))


def _apply_seen_hits(platform, seen_data, seen_hits, cfg):
    """用页面 @@S 回传的看过短码心跳，原地更新在榜日期与智联刷新时间戳。"""
    if not seen_hits:
        return
    today_str = datetime.date.today().isoformat()
    by_code = {}
    for e in _active_seen(seen_data, platform, cfg):
        by_code.setdefault(seen_code(e['id']), []).append(e)
    for code, ts in seen_hits:
        for e in by_code.get(code, ()):
            e['last_seen'] = today_str
            if platform == 'zhilian' and ts:
                e['publishes'] = _merge_publishes(e.get('publishes'), [ts])


def _recent_co_renames(seen_data, r, days, today_date):
    """统计同一家公司同一职位方向在近 days 天内历史看过记录中的不同岗名（含本次）。返回 (总不同岗名数, [(日期, 岗名), ...])。"""
    rk = job_key(r.get('job'))
    c = co_norm(r.get('company'))
    if not rk or len(c) < 2:
        return 1, []
    by_key = {}
    for e in seen_data:
        if not co_eq_n(co_norm(e.get('company')), c):
            continue
        ek = job_key(e.get('job'))
        if not ek or ek == rk:
            continue
        if not same_role_dir(r.get('job'), e.get('job')):
            continue
        ds = _last_seen_str(e)
        d = _parse_day(ds)
        if d is None or (today_date - d).days > days:
            continue
        prev = by_key.get(ek)
        if prev is None or ds > prev[0]:
            by_key[ek] = (ds, e.get('job') or '')
    prior = sorted(by_key.values(), key=lambda x: (x[0], x[1]))
    return len(prior) + 1, prior


def sift(platform, rows, seen_data=None):
    """页面留下的岗位，再按投过、高频刷新、看过、这次重复、反复换名筛一遍。返回 (留下的, 跳过的)。"""
    cfg = load('config.json', {})
    applied = Index(load('applied.json', []))
    seen_list = seen_data if seen_data is not None else load('seen.json', [])
    seen = Index(seen_list)
    kept = Index()
    fq = freq_cfg(cfg) if platform == 'zhilian' else None
    bfq = boss_freq_cfg(cfg) if platform == 'boss' else None
    rfq = rename_freq_cfg(cfg)
    watch_cos, _ = _watch_items(cfg)
    sc = seen_change_cfg(cfg)
    reappear = reappear_days(cfg)
    today_date = datetime.date.today()
    keep, skipped = [], []
    for r in rows:
        e = applied.find(platform, r)
        if e:
            skipped.append(dict(r, why='投过', hit='%s / %s%s' % (e['company'], e['job'], '（%s）' % e['date'] if e.get('date') else ''),
                                diff=verdict(*compare(r, e))))
            continue
        matches = seen.find_all(platform, r)
        if fq:
            recent = _recent_refreshes(matches, _row_refresh_ts(platform, r), fq[0])
            if len(recent) >= fq[1]:
                skipped.append(dict(r, why='高频刷新', hit='%d 天内观测到刷新 %d 次' % (fq[0], len(recent)),
                                    diff='；'.join(recent[-5:])))
                continue
        if bfq and matches:
            swaps = _recent_boss_swaps(matches, r, bfq[0])
            if len(swaps) >= bfq[1]:
                ids_s = '；'.join('%s(%s)' % (d, jid[:8]) for d, jid in swaps[-5:])
                skipped.append(dict(r, why='高频换号',
                                    hit='%d 天内换号 %d 次（HR/薪资未变）' % (bfq[0], len(swaps)),
                                    diff='HR：%s｜薪资：%s｜%s' % (r.get('hr') or '—', r.get('salary') or '—', ids_s)))
                continue
        if matches:
            latest = max(matches, key=lambda x: (_last_seen_str(x), x.get('date') or ''))
            last_d = _parse_day(_last_seen_str(latest))
            gap = (today_date - last_d).days if last_d else None
            if reappear is not None and gap is not None and gap >= reappear:
                same, diff = compare(r, latest)
                r = dict(r, reappeared={'gap': gap, 'prev_date': _last_seen_str(latest), 'diff': verdict(same, diff)})
            elif sc == 'on' and (ch := _seen_change_info(platform, matches, r)):
                r = dict(r, changed=ch)
            else:
                skipped.append(dict(r, why='看过', hit='%s / %s%s' % (latest['company'], latest['job'], '（%s）' % latest['date'] if latest.get('date') else ''),
                                    diff=''))
                continue
        e = kept.find(platform, r)
        if e:
            skipped.append(dict(r, why='重复', hit='%s / %s%s' % (e['company'], e['job'], '（%s）' % e['date'] if e.get('date') else ''),
                                diff=verdict(*compare(r, e))))
            continue
        if rfq:
            total_cnt, prior = _recent_co_renames(seen_list, r, rfq[0], today_date)
            if total_cnt >= rfq[1]:
                hist_s = '、'.join('%s(%s)' % (jb, dt[5:] if len(dt) == 10 else dt) for dt, jb in prior[-5:])
                is_watched = any(co_eq(r.get('company'), wc) for wc in watch_cos)
                if rfq[2] == 'skip' and not is_watched:
                    skipped.append(dict(r, why='反复换名',
                                        hit='%d 天内同方向换名达 %d 次' % (rfq[0], total_cnt),
                                        diff=hist_s))
                    continue
                r = dict(r, rename_warn={'days': rfq[0], 'count': total_cnt, 'hist': hist_s,
                                         'watched_bypass': bool(is_watched and rfq[2] == 'skip')})
        keep.append(r)
        kept.add(dict(r, platform=platform))
    return keep, skipped


def _remember_boss_swaps(platform, boss_freq_hits):
    """将被判为 Boss 高频换号的编号也记入 seen.json，便于后续页面短码先跳过与继续累计。"""
    if boss_freq_hits:
        remember_seen(platform, [], again=boss_freq_hits)


def _remember_rename_skips(platform, rename_hits):
    """将被判为同公司反复换名跳过的编号也记入 seen.json，便于后续页面短码先跳过与继续累计。"""
    if rename_hits:
        remember_seen(platform, [], again=rename_hits)


def remember_seen(platform, rows, again=(), seen_hits=(), freq_hits=()):
    """列给使用者的岗位记为看过；更新在榜日期与智联刷新时间戳，久别重逢的移至末尾并刷新在榜时间。
    again 是按同公司同岗位认出的看过：这次的编号还没记过（换了编号重发，或以前是在另一个平台记的），也记上，
    下次页面按编号就能先跳过，不用每次取回来再由 save 去掉。"""
    seen = load('seen.json', [])
    cfg = load('config.json', {})
    _apply_seen_hits(platform, seen, seen_hits, cfg)
    today = datetime.date.today().isoformat()
    # 先处理久别重逢的同编号条目：抽出来保留首见日期与历史刷新时间，再随 new 追加到末尾，保证未过期编号的顺序不移位
    reapp_meta = {}
    reapp_ids = {r['id'] for r in rows if r.get('reappeared') and r.get('id')}
    if reapp_ids:
        kept_old = []
        for e in seen:
            if e.get('platform') == platform and e.get('id') in reapp_ids:
                reapp_meta[e['id']] = {'date': e.get('date') or today, 'publishes': e.get('publishes') or []}
            else:
                kept_old.append(e)
        seen = kept_old
    # 对本次通过 seen / 高频刷新认出的已有条目，更新其 last_seen 与智联 publishes
    idx = Index(seen)
    for r in list(again) + list(freq_hits):
        ts = _row_refresh_ts(platform, r)
        for m in idx.find_all(platform, r):
            if m.get('platform') == platform and (m.get('id') == r.get('id') or r.get('why') == '高频刷新'):
                m['last_seen'] = today
                if ts:
                    m['publishes'] = _merge_publishes(m.get('publishes'), [ts])
    changed_by_id = {r['id']: r for r in rows if r.get('changed') and r.get('id')}
    if changed_by_id:
        for e in seen:
            if e.get('platform') == platform and e.get('id') in changed_by_id:
                e.update(cmp_fields(changed_by_id[e['id']]))
                e['last_seen'] = today
    have = {(e.get('platform'), e.get('id')) for e in seen}
    new = list(rows) + [r for r in again if (platform, r['id']) not in have]
    added = []
    for r in new:
        entry = dict({'platform': platform, 'id': r['id'], 'company': r['company'], 'job': r['job'], 'date': today}, **cmp_fields(r))
        entry['last_seen'] = today
        if r['id'] in reapp_meta:
            entry['date'] = reapp_meta[r['id']]['date']
        ts = _row_refresh_ts(platform, r)
        old_pubs = reapp_meta.get(r['id'], {}).get('publishes', [])
        if old_pubs or ts:
            entry['publishes'] = _merge_publishes(old_pubs, [ts] if ts else [])
        added.append(entry)
    seen += added
    dump('seen.json', seen)


# 同公司标题相近的岗位：只注明列表里看得到的几项哪些一样、哪些不同，不合并（宁可多列一条）。
# 岗位描述 Boss 列表里没有，智联只有开头七十来个字；全文在岗位页里，工具不点开，要细比请使用者点链接。
CMP = (('salary', '薪资'), ('location', '地点'), ('exp', '经验'), ('degree', '学历'), ('hr', '招聘人'), ('skills', '技能标签'),
       ('desc', '描述开头'))


def cmp_fields(r):
    return {k: r[k] for k, _ in CMP if r.get(k)}


def compare(a, b):
    """返回 (一样的几项, 不一样的几项)。哪边没有这一项就不比。"""
    same, diff = [], []
    for k, name in CMP:
        x, y = str(a.get(k) or '').strip(), str(b.get(k) or '').strip()
        if not x or not y:
            continue
        if (set(x.split('、')) == set(y.split('、'))) if k == 'skills' else x == y:
            same.append(name)
        else:
            diff.append('描述开头不同' if k == 'desc' else '%s：%s / %s' % (name, x[:40], y[:40]))
    return same, diff


def verdict(same, diff, near=False):
    if diff:
        return '；'.join(diff)
    if same:
        return '能比的几项都一样' + ('，可能只是改了标题' if near else '')
    return '那条没存详细信息，点链接对比'


def near_title(a, b):
    """标题相近：整理后一个包含另一个，但不算同一个岗位（同一个岗位已按重复、看过、投过跳过）。"""
    x, y = job_norm(a), job_norm(b)
    if len(x) < 2 or len(y) < 2 or job_key(a) == job_key(b):
        return False
    return x in y or y in x


def find_near(platform, rows):
    """留下的岗位里，和这次前面列出的、看过的、投过的同公司标题相近的，记在 r['near']。返回有相近的条数。"""
    pools = []
    for why, entries in (('投过的', load('applied.json', [])), ('看过的', load('seen.json', []))):
        by = {}
        for e in entries:
            by.setdefault(co_norm(e.get('company')), []).append(e)
        pools.append((why, by))
    n = 0
    for i, r in enumerate(rows):
        c = co_norm(r['company'])
        hits = [('第 %d 条「%s」' % (j + 1, rows[j]['job']), rows[j]) for j in range(i)
                if co_eq_n(co_norm(rows[j]['company']), c) and near_title(r['job'], rows[j]['job'])]
        for why, by in pools:
            for ec, es in by.items():
                if co_eq_n(ec, c):
                    for e in reversed(es):  # 新记的在前
                        if near_title(r['job'], e['job']):
                            other = e.get('platform') and e['platform'] != platform
                            hits.append(('%s%s「%s」%s' % (why, '（%s）' % PLATFORMS[e['platform']] if other else '', e['job'],
                                                         '（%s）' % e['date'] if e.get('date') else ''), e))
        out, labels = [], set()
        for label, o in hits:
            if label not in labels and len(out) < 3:
                labels.add(label)
                same, diff = compare(r, o)
                out.append({'with': label, 'same': '、'.join(same) or '—', 'diff': verdict(same, diff, near=True)})
        if out:
            r['near'] = out
            n += 1
    return n


JD_MIN_LEN = 24
JD_SIM_THRESHOLD = 0.75
JD_MAX_STORE = 600


def _jd_norm(s):
    """提取 JD 中连续的中文、英文与数字，去掉标点空白，用于比对换名重发。"""
    return re.sub(r'[^\u4e00-\u9fffa-z0-9]+', '', str(s or '').lower())[:JD_MAX_STORE]


def _jd_sim(a, b):
    """计算两段 JD 的相似度（只计长度 >= 4 的连续重合片段占较短文本的比例，兼容智联列表前缀与完整 JD 跨平台比对）。"""
    na, nb = _jd_norm(a), _jd_norm(b)
    shorter = min(len(na), len(nb))
    if shorter < JD_MIN_LEN:
        return 0.0
    sm = difflib.SequenceMatcher(None, na, nb, autojunk=False)
    matched = sum(blk.size for blk in sm.get_matching_blocks() if blk.size >= 4)
    return matched / shorter


def find_jd_similar(platform, rows):
    """留下的岗位若有 JD 文本（如智联列表描述开头），与同公司不同岗名的本次/历史带 JD 记录比对，命中高相似记入 r['jd_sim']。"""
    jd_pools = []
    for why, entries in (('投过的', load('applied.json', [])), ('看过的', load('seen.json', []))):
        by = {}
        for e in entries:
            if len(_jd_norm(e.get('desc'))) >= JD_MIN_LEN:
                by.setdefault(co_norm(e.get('company')), []).append(e)
        jd_pools.append((why, by))
    n = 0
    for i, r in enumerate(rows):
        if len(_jd_norm(r.get('desc'))) < JD_MIN_LEN:
            continue
        c = co_norm(r['company'])
        rk = job_key(r['job'])
        hits = []
        for j in range(i):
            o = rows[j]
            if co_eq_n(co_norm(o['company']), c) and job_key(o['job']) != rk:
                sim = _jd_sim(r['desc'], o.get('desc'))
                if sim >= JD_SIM_THRESHOLD:
                    hits.append((sim, '第 %d 条「%s」' % (j + 1, o['job']), o))
        for why, by in jd_pools:
            for ec, es in by.items():
                if co_eq_n(ec, c):
                    for e in reversed(es):
                        if job_key(e.get('job')) == rk:
                            continue
                        sim = _jd_sim(r['desc'], e.get('desc'))
                        if sim >= JD_SIM_THRESHOLD:
                            other = e.get('platform') and e['platform'] != platform
                            label = '%s%s「%s」%s' % (why, '（%s）' % PLATFORMS[e['platform']] if other else '', e['job'],
                                                     '（%s）' % e['date'] if e.get('date') else '')
                            hits.append((sim, label, e))
        hits.sort(key=lambda x: -x[0])
        out, labels = [], set()
        for sim, label, o in hits:
            if label not in labels and len(out) < 3:
                labels.add(label)
                same, diff = compare(r, o)
                out.append({'with': label, 'sim': int(round(sim * 100)), 'same': '、'.join(same) or '—', 'diff': verdict(same, diff, near=True)})
        if out:
            r['jd_sim'] = out
            n += 1
    return n


def find_familiar(platform, rows, seen_data):
    """老熟人 / 换名预警（只提醒不跳过）：命中已投同方向、7 天内同方向第 2 个不同岗名、或历史曾被排除 ≥ 1 次时记入 r['familiar']。"""
    applied_list = load('applied.json', [])
    rev_batches = load('review.json', {'batches': []}).get('batches', [])
    today_date = datetime.date.today()
    n = 0
    for r in rows:
        c = co_norm(r.get('company'))
        rk = job_key(r.get('job'))
        if len(c) < 2:
            continue
        tags, tips = [], []
        # 1. 已投同方向换名（跨平台）
        app_hits = []
        for e in reversed(applied_list):
            if co_eq_n(co_norm(e.get('company')), c) and job_key(e.get('job')) != rk and same_role_dir(r.get('job'), e.get('job')):
                ep = e.get('platform')
                ps = ('（%s）' % PLATFORMS[ep]) if (ep and ep != platform and ep in PLATFORMS) else ''
                dt = e.get('date') or ''
                app_hits.append('%s%s%s' % (e.get('job') or '', ps, ('(%s)' % dt[5:]) if len(dt) == 10 else (f'({dt})' if dt else '')))
                if len(app_hits) >= 2:
                    break
        if app_hits:
            tags.append('已投同方向')
            tips.append('已投同方向：' + '、'.join(app_hits))
        # 2. 7 天内同方向换到第 2 个不同岗名（未触发 rename_warn 时单标）
        if not r.get('rename_warn'):
            cnt7, prior7 = _recent_co_renames(seen_data, r, RENAME_EARLY_DAYS, today_date)
            if cnt7 >= 2:
                hist7 = '、'.join('%s(%s)' % (jb, dt[5:] if len(dt) == 10 else dt) for dt, jb in prior7[-3:])
                tags.append('%d天第%d岗' % (RENAME_EARLY_DAYS, cnt7))
                tips.append('%d天内同方向第%d岗：%s' % (RENAME_EARLY_DAYS, cnt7, hist7))
        # 3. 曾推荐未投（pass / wait_user，或明确标过「本次不投」）与历史规则排除
        unapplied, excl = [], []
        for b in rev_batches:
            for x in b.get('items', []):
                if not co_eq_n(co_norm(x.get('company')), c):
                    continue
                st = x.get('status')
                rsn = str(x.get('reason') or '')
                dt = x.get('updated') or b.get('date') or ''
                jb = x.get('job') or ''
                if st in ('pass', 'wait_user') or (st in ('exclude', 'excluded') and '不投' in rsn):
                    unapplied.append((dt, jb, rsn))
                elif st in ('exclude', 'excluded'):
                    excl.append((dt, jb, rsn))
        if unapplied:
            unapplied.sort(key=lambda t: t[0], reverse=True)
            dt, jb, _ = unapplied[0]
            tags.append('曾推未投')
            tips.append('曾推荐未投：%s(%s)' % (jb, dt[5:] if len(dt) == 10 else dt))
        if excl:
            excl.sort(key=lambda t: t[0], reverse=True)
            dt, jb, rsn = excl[0]
            tags.append('曾排%d次' % len(excl))
            tips.append('历史曾排除%d次（最近 %s %s%s）' % (
                len(excl), dt[5:] if len(dt) == 10 else dt, jb, ('：' + rsn[:35]) if rsn else ''))
        if tags:
            r['familiar'] = {'tag': '★' + '/'.join(tags), 'tip': '；'.join(tips)}
            n += 1
    return n


def find_watch(rows, cfg):
    """用关注清单匹配留下的岗位（仅高亮提醒，不筛选）。返回命中的条数。"""
    companies, words = _watch_items(cfg)
    if not companies and not words:
        return 0
    n = 0
    for r in rows:
        hits = ['关注公司：' + c for c in companies if co_eq(r.get('company'), c)]
        blob = norm(' '.join(str(r.get(k) or '') for k in ('job', 'skills', 'desc')))
        hits += ['关注词：' + w for w in words if norm(w) in blob]
        if hits:
            r['watch'] = hits
            n += 1
    return n


def summary(m):
    p = m['platform']
    s = '%s · %s：翻到「%s」，共读 %d 条，留下 %d 条。黑名单跳过 %d 条' % (PLATFORMS[p], m['tag'], m['why'], m['total'], m['kept'], m['blocked'])
    if p == 'zhilian':
        s += '，超过 %d 天跳过 %d 条，发布时间不明跳过 %d 条' % (m['days'], m['old'], m['unknown'])
        if m.get('refresh') != 'latest':
            s += '（凌晨刷新又查不到首次发布）'
        if m.get('oldr'):
            s += '，首次发布超过 %d 天（%d 天以内）的老岗位跳过 %d 条' % (m['oldr'][0], m['oldr'][1], m['stale'])
    s += '，关键词跳过 %d 条' % m['kw']
    if m['kwd']:
        s += '（%s）' % '、'.join('%s %d 条' % (w, n) for w, n in m['kwd'].items())
    s += '，投过的跳过 %d 条，看过的跳过 %d 条，重复的丢掉 %d 条' % (m['applied'], m['seen'], m['dup'])
    if m.get('freq'):
        fq = m.get('freqr') or list(FREQ_DEFAULT)
        s += '，高频刷新老岗跳过 %d 条（%d 天内刷新达 %d 次及以上）' % (m['freq'], fq[0], fq[1])
    if m.get('boss_freq'):
        bfq = m.get('boss_freqr') or list(BOSS_FREQ_DEFAULT)
        s += '，高频换号老岗跳过 %d 条（%d 天内换号达 %d 次及以上且 HR/薪资未变）' % (m['boss_freq'], bfq[0], bfq[1])
    if m.get('rename_freq'):
        rfq = m.get('rename_freqr') or list(RENAME_FREQ_DEFAULT)
        s += '，反复换名老岗跳过 %d 条（%d 天内同方向换名达 %d 次及以上）' % (m['rename_freq'], rfq[0], rfq[1])
    if m.get('reappeared'):
        s += '。其中 %d 条是你 %d 天前看过、消失很久又重新出现的（已标出提醒）' % (m['reappeared'], m.get('reappear_days') or REAPPEAR_DEFAULT)
    if m.get('changed'):
        s += '。其中 %d 条同公司同岗位重发时招聘人或薪资/要求有变动（已标出差异提醒）' % m['changed']
    if m.get('jd_sim'):
        s += '。其中 %d 条疑似换名重发（同公司 JD 高度相似，已标出提醒）' % m['jd_sim']
    if m.get('rename_warn'):
        s += '。其中 %d 条同公司同方向近期反复换名挂岗（已标出提醒）' % m['rename_warn']
    if m.get('familiar'):
        s += '。其中 %d 条命中老熟人/换名预警（已投同方向、%d 天内同方向第 2 岗、曾推荐未投或历史曾排除，已标出提醒）' % (m['familiar'], RENAME_EARLY_DAYS)
    if m.get('watch'):
        s += '。特别留意命中 %d 条，已列在清单最前面' % m['watch']
    if m.get('near'):
        s += '。同公司标题相近的 %d 条，没合并，异同列在清单后面' % m['near']
    if p == 'zhilian':
        if m['sort'] != '最新':
            s += '。注意：没能切到「最新」排序，所以没按天数提前停，一直翻到了底'
    else:
        s += '。Boss 网页不显示发布时间，没按天数筛'
    return s


def render_md(m, rows, blocked, skipped=()):
    p = m['platform']
    cell = lambda s: str(s).replace('|', '／')
    out = ['# %s · %s · %s' % (PLATFORMS[p], m['tag'], datetime.datetime.now().strftime('%Y-%m-%d %H:%M')), '',
           summary(m) + '。拦法：' + MODES.get(m['mode'], m['mode']) + '。', '']
    if m.get('groups'):
        out += [groups_text(m['groups'], len(rows)), '', '| 岗位名 | 条数 |', '|---|---|'] + \
               ['| %s | %d |' % (cell(name), n) for name, n in m['groups']] + ['']
    watched = [(i, r) for i, r in enumerate(rows, 1) if r.get('watch')]
    if watched:
        out += ['## 特别留意命中', '', '| # | 公司 | 岗位 | 地点 | 薪资 | 发布时间 | 命中关注 | 链接 |', '|---|---|---|---|---|---|---|---|']
        for i, r in watched:
            pub = r['published'] or ('不显示' if p == 'boss' else '不明')
            if r.get('note'):
                pub += '（' + r['note'] + '）'
            out.append('| %d | %s | %s | %s | %s | %s | %s | [打开](%s) |' % (
                i, cell(r['company']), cell(r['job']), cell(r.get('location') or '—'),
                cell(r['salary']), cell(pub), cell('、'.join(r['watch'])), r['link']))
        out.append('')
    reapp = [(i, r) for i, r in enumerate(rows, 1) if r.get('reappeared')]
    if reapp:
        out += ['## 久别重逢提醒', '', '| # | 公司 | 岗位 | 地点 | 薪资 | 发布时间 | 提醒 | 链接 |', '|---|---|---|---|---|---|---|---|']
        for i, r in reapp:
            pub = r['published'] or ('不显示' if p == 'boss' else '不明')
            if r.get('note'):
                pub += '（' + r['note'] + '）'
            ra = r['reappeared']
            tip = '上次见于 %s（已间隔 %d 天，疑似重招）；%s' % (ra['prev_date'], ra['gap'], ra['diff'])
            out.append('| %d | %s | %s | %s | %s | %s | %s | [打开](%s) |' % (
                i, cell(r['company']), cell(r['job']), cell(r.get('location') or '—'),
                cell(r['salary']), cell(pub), cell(tip), r['link']))
        out.append('')
    ch_rows = [(i, r) for i, r in enumerate(rows, 1) if r.get('changed')]
    if ch_rows:
        out += ['', '## 换人/改薪重发提醒', '', '| # | 公司 | 岗位 | 地点 | 薪资 | 发布时间 | 变动对比 | 链接 |', '|---|---|---|---|---|---|---|---|']
        for i, r in ch_rows:
            pub = r['published'] or ('不显示' if p == 'boss' else '不明')
            if r.get('note'):
                pub += '（' + r['note'] + '）'
            ch = r['changed']
            tip = '对比上次（%s）：%s' % (ch['prev_date'] or '之前', ch['diff'])
            out.append('| %d | %s | %s | %s | %s | %s | %s | [打开](%s) |' % (
                i, cell(r['company']), cell(r['job']), cell(r.get('location') or '—'),
                cell(r['salary']), cell(pub), cell(tip), r['link']))
        out.append('')
    jd_rows = [(i, r) for i, r in enumerate(rows, 1) if r.get('jd_sim')]
    if jd_rows:
        out += ['', '## 疑似换名重发提醒（同公司 JD 高度相似）', '', '| # | 公司 | 岗位 | 地点 | 薪资 | 发布时间 | 相似历史岗位 | 链接 |', '|---|---|---|---|---|---|---|---|']
        for i, r in jd_rows:
            pub = r['published'] or ('不显示' if p == 'boss' else '不明')
            if r.get('note'):
                pub += '（' + r['note'] + '）'
            tip = '；'.join('相似度 %d%%：%s' % (x['sim'], x['with']) for x in r['jd_sim'])
            out.append('| %d | %s | %s | %s | %s | %s | %s | [打开](%s) |' % (
                i, cell(r['company']), cell(r['job']), cell(r.get('location') or '—'),
                cell(r['salary']), cell(pub), cell(tip), r['link']))
        out.append('')
    rw_rows = [(i, r) for i, r in enumerate(rows, 1) if r.get('rename_warn')]
    if rw_rows:
        out += ['', '## 反复换名挂岗提醒（同公司同方向多轮换名）', '', '| # | 公司 | 岗位 | 地点 | 薪资 | 发布时间 | 近期换名记录 | 链接 |', '|---|---|---|---|---|---|---|---|']
        for i, r in rw_rows:
            pub = r['published'] or ('不显示' if p == 'boss' else '不明')
            if r.get('note'):
                pub += '（' + r['note'] + '）'
            rw = r['rename_warn']
            prefix = '关注公司保底提醒｜' if rw.get('watched_bypass') else ''
            tip = '%s%d 天内同方向已换名 %d 次：%s' % (prefix, rw['days'], rw['count'], rw['hist'])
            out.append('| %d | %s | %s | %s | %s | %s | %s | [打开](%s) |' % (
                i, cell(r['company']), cell(r['job']), cell(r.get('location') or '—'),
                cell(r['salary']), cell(pub), cell(tip), r['link']))
        out.append('')
    fam_rows = [(i, r) for i, r in enumerate(rows, 1) if r.get('familiar')]
    if fam_rows:
        out += ['', '## 老熟人 / 换名预警提醒（已投同方向 · %d天第2岗 · 曾推未投 · 历史曾排除）' % RENAME_EARLY_DAYS, '',
                '| # | 公司 | 岗位 | 地点 | 薪资 | 发布时间 | 预警说明 | 链接 |', '|---|---|---|---|---|---|---|---|']
        for i, r in fam_rows:
            pub = r['published'] or ('不显示' if p == 'boss' else '不明')
            if r.get('note'):
                pub += '（' + r['note'] + '）'
            out.append('| %d | %s | %s | %s | %s | %s | %s | [打开](%s) |' % (
                i, cell(r['company']), cell(r['job']), cell(r.get('location') or '—'),
                cell(r['salary']), cell(pub), cell(r['familiar']['tip']), r['link']))
        out.append('')
    out += ['| # | 公司 | 岗位 | 地点 | 薪资 | 发布时间 | 链接 |', '|---|---|---|---|---|---|---|']
    for i, r in enumerate(rows, 1):
        pub = r['published'] or ('不显示' if p == 'boss' else '不明')
        if r.get('note'):
            pub += '（' + r['note'] + '）'
        ra_mark = '（★时隔 %d 天重现）' % r['reappeared']['gap'] if r.get('reappeared') else ''
        ch_mark = '（★条件变动：%s）' % r['changed']['diff'] if r.get('changed') else ''
        jd_mark = '（★疑似换名重发）' if r.get('jd_sim') else ''
        rw_mark = '（★%d天换名%d次）' % (r['rename_warn']['days'], r['rename_warn']['count']) if r.get('rename_warn') else ''
        fam_mark = '（%s）' % r['familiar']['tag'] if r.get('familiar') else ''
        job = r['job'] + ('（★留意：' + '、'.join(r['watch']) + '）' if r.get('watch') else '') + ra_mark + ch_mark + jd_mark + rw_mark + fam_mark + ('（有相近的，见下表）' if r.get('near') else '')
        out.append('| %d | %s | %s | %s | %s | %s | [打开](%s) |' % (i, cell(r['company']), cell(job), cell(r.get('location') or '—'),
                                                         cell(r['salary']), cell(pub), r['link']))
    near = [(i, r, x) for i, r in enumerate(rows, 1) for x in r.get('near', [])]
    if near:
        out += ['', '## 同公司标题相近的', '',
                '没合并，比的是列表里看得到的几项（薪资、地点、经验、学历、招聘人、技能标签，智联还有描述开头）；'
                '岗位描述全文在岗位页里，要细比请点两条的链接。', '',
                '| # | 公司 | 岗位 | 相近的 | 一样的 | 不一样的 |', '|---|---|---|---|---|---|']
        out += ['| %d | %s | %s | %s | %s | %s |' % (i, cell(r['company']), cell(r['job']), cell(x['with']), cell(x['same']), cell(x['diff']))
                for i, r, x in near]
    if blocked:
        out += ['', '## 黑名单拦下的', '', '| 公司 | 岗位 | 命中的黑名单 |', '|---|---|---|']
        out += ['| %s | %s | %s |' % (cell(r['company']), cell(r['job']), cell(r['hit'])) for r in blocked]
    # 看过的只给个数（可能很多）；投过的、重复的、高频刷新的逐条列，方便核对有没有误杀
    few = [r for r in skipped if r['why'] in ('投过', '重复')]
    if few:
        out += ['', '## 投过、重复跳过的', '', '| 原因 | 公司 | 岗位 | 薪资 | 对上的 | 和对上的那条比 |', '|---|---|---|---|---|---|']
        out += ['| %s | %s | %s | %s | %s | %s |' % (r['why'], cell(r['company']), cell(r['job']), cell(r['salary']), cell(r['hit']),
                                                 cell(r.get('diff') or '—')) for r in few]
    freq_rows = [r for r in skipped if r['why'] == '高频刷新']
    if freq_rows:
        out += ['', '## 高频刷新老岗跳过的', '', '| 公司 | 岗位 | 地点 | 薪资 | 命中规则 | 观测到的刷新时间 |', '|---|---|---|---|---|---|']
        out += ['| %s | %s | %s | %s | %s | %s |' % (
            cell(r['company']), cell(r['job']), cell(r.get('location') or '—'), cell(r['salary']),
            cell(r['hit']), cell(r.get('diff') or '—')) for r in freq_rows]
    boss_freq_rows = [r for r in skipped if r['why'] == '高频换号']
    if boss_freq_rows:
        out += ['', '## 高频换号老岗跳过的', '', '| 公司 | 岗位 | 地点 | 薪资 | 命中规则 | 换号与 HR/薪资记录 |', '|---|---|---|---|---|---|']
        out += ['| %s | %s | %s | %s | %s | %s |' % (
            cell(r['company']), cell(r['job']), cell(r.get('location') or '—'), cell(r['salary']),
            cell(r['hit']), cell(r.get('diff') or '—')) for r in boss_freq_rows]
    rename_rows = [r for r in skipped if r['why'] == '反复换名']
    if rename_rows:
        out += ['', '## 反复换名老岗跳过的', '', '| 公司 | 岗位 | 地点 | 薪资 | 命中规则 | 近期换过的岗名与日期 |', '|---|---|---|---|---|---|']
        out += ['| %s | %s | %s | %s | %s | %s |' % (
            cell(r['company']), cell(r['job']), cell(r.get('location') or '—'), cell(r['salary']),
            cell(r['hit']), cell(r.get('diff') or '—')) for r in rename_rows]
    return '\n'.join(out) + '\n'


# ---------- profile / company / review（精炼持久化） ----------
def _merge_list_unique(dst, items):
    for x in items:
        s = str(x or '').strip()
        if s and s not in dst:
            dst.append(s)


def _read_json_arg(file_arg, json_arg, label='JSON'):
    if file_arg and json_arg:
        raise Stop('--file 和 --json 只能写一个')
    if file_arg:
        try:
            with open(file_arg, encoding='utf-8') as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as err:
            raise Stop('读取 %s 失败：%s' % (label, err))
    if json_arg:
        try:
            return json.loads(json_arg)
        except json.JSONDecodeError as err:
            raise Stop('解析 %s 失败：%s' % (label, err))
    return None


def _deep_merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            _deep_merge(dst[k], v)
        else:
            dst[k] = v


def cmd_profile(args):
    prof = load('profile.json', {})
    sub = args[0] if args else 'show'
    rest = args[1:]
    if sub == 'show':
        if not prof:
            print('个人精炼规则与背景档案：还没记过（第一次精炼或拟招呼语确认后用 profile set 存下，跨对话自动沿用）')
            return 0
        rules = prof.get('rules') or {}
        pack = prof.get('pack') or {}
        bg = prof.get('background') or {}
        print('个人精炼规则与背景档案（更新于 %s）：' % (prof.get('updated') or '未知'))
        r_parts = []
        if rules.get('hard'):
            r_parts.append('硬条件：' + '、'.join(str(x) for x in rules['hard']))
        for k, label in (('salary_min', '底薪门槛'), ('commute', '通勤/地点'), ('rest', '作息'), ('overtime', '加班'), ('duties_prefer', '偏向职责'), ('duties_avoid', '排斥职责'), ('note', '补充')):
            if rules.get(k):
                val = '、'.join(str(x) for x in rules[k]) if isinstance(rules[k], list) else str(rules[k])
                r_parts.append('%s：%s' % (label, val))
        print('- 个人硬条件：' + ('；'.join(r_parts) if r_parts else '未设'))
        if not pack or not pack.get('configured'):
            print('- 可选核查经验（1–10 项）：尚未选择（默认全关）')
        else:
            items = pack.get('items') or {}
            if not items:
                print('- 可选核查经验（1–10 项）：已确认全部不启用')
            else:
                descs = []
                for k in sorted(items, key=lambda x: (int(x) if str(x).isdigit() else 999, str(x))):
                    v = items[k] if isinstance(items[k], dict) else {'action': str(items[k])}
                    extra = []
                    if v.get('action'):
                        extra.append('仅提醒' if v['action'] == 'remind' else ('排除' if v['action'] == 'exclude' else str(v['action'])))
                    if v.get('threshold'):
                        extra.append('阈值 ' + str(v['threshold']))
                    if v.get('industries'):
                        extra.append('行业序号 ' + ','.join(map(str, v['industries'])))
                    if v.get('sub'):
                        extra.append('子类 ' + ','.join(map(str, v['sub'])))
                    descs.append('第%s项(%s)' % (k, '，'.join(extra) or '启用'))
                print('- 可选核查经验（1–10 项）：' + '；'.join(descs))
            if pack.get('gap_policy'):
                gp = pack['gap_policy']
                print('- 条件不完全符合时：%s%s' % (gp, '（阈值 %s）' % pack['gap_limit'] if pack.get('gap_limit') else ''))
        b_parts = []
        for k, label in (('education', '学历'), ('years', '年限')):
            if bg.get(k):
                b_parts.append('%s：%s' % (label, bg[k]))
        if bg.get('tasks'):
            b_parts.append('做过的事：' + '、'.join(str(x) for x in bg['tasks']))
        if bg.get('highlights'):
            b_parts.append('经历要点：' + '；'.join(str(x) for x in bg['highlights']))
        if bg.get('status') or bg.get('available'):
            st = '%s / 到岗：%s（记于 %s，跨天写招呼语前轻确认一句）' % (
                bg.get('status') or '未填', bg.get('available') or '未填', bg.get('status_updated') or '未知')
            b_parts.append('就业状态：' + st)
        print('- 个人背景与经历：' + ('；'.join(b_parts) if b_parts else '未设'))
        return 0
    if sub == 'clear':
        if prof:
            dump('profile.json', {})
        print('已清空个人精炼规则与背景档案（原档案已自动备份在 backups/）')
        return 0
    if sub == 'set':
        fn, rest = _pop_opt(rest, '--file')
        js, rest = _pop_opt(rest, '--json')
        replace, rest = _pop_opt(rest, '--replace', needs_val=False)
        payload = _read_json_arg(fn, js, '档案 JSON')
        if payload is not None and not isinstance(payload, dict):
            raise Stop('档案 JSON 必须是对象（含 rules / pack / background）')
        cur = {} if replace else dict(prof)
        if payload:
            for k in payload:
                if k not in ('rules', 'pack', 'background'):
                    raise Stop('档案里只能包含 rules、pack、background，收到：' + str(k))
            _deep_merge(cur, payload)
        rules = cur.setdefault('rules', {})
        bg = cur.setdefault('background', {})
        today = datetime.date.today().isoformat()
        status_touched = False
        while rest:
            flag = rest[0]
            if flag in ('--hard', '--salary', '--commute', '--education', '--years', '--task', '--highlight', '--status', '--available'):
                if len(rest) < 2:
                    raise Stop(flag + ' 后面要写内容')
                val = rest[1].strip()
                rest = rest[2:]
                if flag == '--hard':
                    _merge_list_unique(rules.setdefault('hard', []), [val])
                elif flag == '--salary':
                    rules['salary_min'] = val
                elif flag == '--commute':
                    rules['commute'] = val
                elif flag == '--education':
                    bg['education'] = val
                elif flag == '--years':
                    bg['years'] = val
                elif flag == '--task':
                    _merge_list_unique(bg.setdefault('tasks', []), [val])
                elif flag == '--highlight':
                    _merge_list_unique(bg.setdefault('highlights', []), [val])
                elif flag == '--status':
                    bg['status'] = val
                    status_touched = True
                elif flag == '--available':
                    bg['available'] = val
                    status_touched = True
            else:
                raise Stop('不认识的参数：' + flag)
        if not payload and not cur.get('rules') and not cur.get('pack') and not cur.get('background'):
            raise Stop('没有收到要保存的内容：用 --file、--json 或 --hard/--education 等参数')
        if status_touched or (isinstance(payload, dict) and isinstance(payload.get('background'), dict)
                              and any(k in payload['background'] for k in ('status', 'available'))):
            cur.setdefault('background', {})['status_updated'] = today
        cur['updated'] = today
        dump('profile.json', cur)
        print('已保存个人精炼规则与背景档案（data/profile.json）。新对话可直接读取沿用。')
        return 0
    raise Stop('profile 后面只能是 show、set、clear')


def _company_age_text(checked_at):
    d = _parse_day(checked_at)
    if not d:
        return checked_at or '日期未知'
    gap = (datetime.date.today() - d).days
    return '%s（%d 天前）' % (checked_at, max(0, gap))


def _format_company(c):
    parts = []
    for k, label in (('business', '主营'), ('industry', '行业'), ('reg_capital', '注册资本'), ('founded', '成立'),
                     ('reg_addr', '登记地'), ('work_addr', '工作地'), ('rest_clue', '作息线索'), ('reviews', '评价'), ('note', '备注')):
        if c.get(k):
            parts.append('%s：%s' % (label, c[k]))
    if c.get('sources'):
        parts.append('来源：%s' % '、'.join(str(x) for x in c['sources']))
    return '%s（最近核查 %s）：%s' % (c.get('company') or '未知公司', _company_age_text(c.get('checked_at')), '；'.join(parts) or '仅留名')


def cmd_company(args):
    cs = load('companies.json', [])
    sub = args[0] if args else 'list'
    rest = args[1:]
    if sub == 'list':
        if not cs:
            print('已核查公司备忘是空的')
            return 0
        for i, c in enumerate(cs, 1):
            print('%d. %s' % (i, _format_company(c)))
        return 0
    if sub == 'get':
        if not rest or not rest[0].strip():
            raise Stop('要写公司名：company get 公司名')
        name = rest[0].strip()
        hits = [c for c in cs if co_eq(c.get('company'), name)]
        if not hits:
            print('还没查过这家公司：%s' % name)
            return 0
        for c in hits:
            print(_format_company(c))
        return 0
    if sub == 'check':
        fn, rest = _pop_opt(rest, '--file')
        names = []
        if fn:
            data = _read_json_arg(fn, None, '公司名单 JSON')
            raw = data.get('companies', data) if isinstance(data, dict) else data
            if not isinstance(raw, list):
                raise Stop('公司名单 JSON 需要数组或含 companies 数组')
            for x in raw:
                nm = x.get('company') if isinstance(x, dict) else str(x)
                if nm and nm.strip() and nm.strip() not in names:
                    names.append(nm.strip())
        names += [a.strip() for a in rest if a.strip() and a.strip() not in names]
        if not names:
            raise Stop('要写公司名或 --file 名单.json')
        for nm in names:
            hits = [c for c in cs if co_eq(c.get('company'), nm)]
            if hits:
                print('[已核过] %s → %s' % (nm, _format_company(hits[0])))
            else:
                print('[未查过] %s' % nm)
        return 0
    if sub == 'save':
        fn, rest = _pop_opt(rest, '--file')
        js, rest = _pop_opt(rest, '--json')
        payload = _read_json_arg(fn, js, '公司结论 JSON')
        rows = []
        if payload is not None:
            raw = payload.get('companies', [payload]) if isinstance(payload, dict) else payload
            if not isinstance(raw, list):
                raise Stop('公司结论 JSON 需要对象或数组')
            rows.extend(raw)
        else:
            item = {}
            while rest:
                flag = rest[0]
                key_map = {'--company': 'company', '--business': 'business', '--industry': 'industry',
                           '--reg-capital': 'reg_capital', '--founded': 'founded', '--reg-addr': 'reg_addr',
                           '--work-addr': 'work_addr', '--rest-clue': 'rest_clue', '--reviews': 'reviews',
                           '--note': 'note', '--checked-at': 'checked_at'}
                if flag in key_map:
                    if len(rest) < 2:
                        raise Stop(flag + ' 后面要写内容')
                    item[key_map[flag]] = rest[1].strip()
                    rest = rest[2:]
                elif flag == '--source':
                    if len(rest) < 2:
                        raise Stop('--source 后面要写来源')
                    _merge_list_unique(item.setdefault('sources', []), [rest[1].strip()])
                    rest = rest[2:]
                else:
                    raise Stop('不认识的参数：' + flag)
            if item:
                rows.append(item)
        if not rows:
            raise Stop('要提供公司核查信息（--company ... 或 --file / --json）')
        today = datetime.date.today().isoformat()
        added = updated = 0
        for r in rows:
            if not isinstance(r, dict) or not str(r.get('company') or '').strip():
                raise Stop('每条公司结论都要有非空的 company')
            name = r['company'].strip()
            hit = next((c for c in cs if co_eq(c.get('company'), name)), None)
            if hit:
                for k in ('business', 'industry', 'reg_capital', 'founded', 'reg_addr', 'work_addr', 'rest_clue', 'reviews', 'note'):
                    if r.get(k):
                        hit[k] = str(r[k]).strip()
                if r.get('sources'):
                    _merge_list_unique(hit.setdefault('sources', []), r['sources'])
                hit['checked_at'] = str(r.get('checked_at') or today)[:10]
                if len(name) > len(hit.get('company') or ''):
                    hit['company'] = name
                updated += 1
            else:
                entry = {'company': name, 'checked_at': str(r.get('checked_at') or today)[:10]}
                for k in ('business', 'industry', 'reg_capital', 'founded', 'reg_addr', 'work_addr', 'rest_clue', 'reviews', 'note'):
                    if r.get(k):
                        entry[k] = str(r[k]).strip()
                if r.get('sources'):
                    entry['sources'] = [str(x).strip() for x in r['sources'] if str(x).strip()]
                cs.append(entry)
                added += 1
        dump('companies.json', cs)
        print('已保存公司核查备忘：新增 %d 家，更新 %d 家（共 %d 家，仅作速查复用，不自动入黑名单）。' % (added, updated, len(cs)))
        return 0
    if sub == 'remove':
        if not rest or not re.fullmatch(r'\d+', rest[0]) or not 1 <= int(rest[0]) <= len(cs):
            raise Stop('要写 company list 里的序号（1-%d）' % len(cs))
        c = cs.pop(int(rest[0]) - 1)
        dump('companies.json', cs)
        print('已删公司备忘：%s（剩 %d 家）' % (c.get('company'), len(cs)))
        return 0
    raise Stop('company 后面只能是 list、get、check、save、remove')


REVIEW_STATUSES = {'pending': '待复核', 'pass': '合格', 'exclude': '已排除', 'wait_user': '待定', 'applied': '已投'}


def _review_register(platform, tag, result_path, rows):
    if not rows:
        return
    rev = load('review.json', {'batches': []})
    batches = rev.setdefault('batches', [])
    today = datetime.date.today().isoformat()
    items = []
    for i, r in enumerate(rows, 1):
        items.append({
            'seq': i, 'id': r.get('id') or '', 'company': r.get('company') or '', 'job': r.get('job') or '',
            'salary': r.get('salary') or '', 'location': r.get('location') or '', 'link': r.get('link') or '',
            'status': 'pending', 'reason': '', 'updated': today,
        })
    batches.append({'result': result_path, 'platform': platform, 'tag': tag or '列表', 'date': today, 'archived': '', 'items': items})
    if len(batches) > 60:
        keep_open = [b for b in batches if any(x.get('status') in ('pending', 'wait_user') for x in b.get('items', []))]
        keep_done = [b for b in batches if b not in keep_open][-40:]
        rev['batches'] = sorted(keep_open + keep_done, key=lambda b: b.get('result', ''))
    dump('review.json', rev)


def _company_history_line(company, current_job, seen_data, rev_batches, companies):
    """汇总一家公司的历史出现与排除轨迹，供 review next 直接展示，防复核时只看单条忘历史。"""
    c = co_norm(company)
    rk = job_key(current_job)
    if len(c) < 2:
        return ''
    today_date = datetime.date.today()
    other_jobs = {}
    for e in seen_data:
        if not co_eq_n(co_norm(e.get('company')), c):
            continue
        ek = job_key(e.get('job'))
        if not ek or ek == rk:
            continue
        ds = _last_seen_str(e)
        d = _parse_day(ds)
        if d is not None and (today_date - d).days > 90:
            continue
        prev = other_jobs.get(ek)
        if prev is None or ds > prev[0]:
            other_jobs[ek] = (ds, e.get('job') or '')
    unapplied, excl = [], []
    for b in rev_batches:
        for x in b.get('items', []):
            if not co_eq_n(co_norm(x.get('company')), c):
                continue
            st = x.get('status')
            rsn = str(x.get('reason') or '')
            dt = x.get('updated') or b.get('date') or ''
            jb = x.get('job') or ''
            if st in ('pass', 'wait_user') or (st in ('exclude', 'excluded') and '不投' in rsn):
                unapplied.append((dt, jb, rsn))
            elif st in ('exclude', 'excluded'):
                excl.append((dt, jb, rsn))
    memo = next((m for m in reversed(companies) if co_eq_n(co_norm(m.get('company')), c)), None)
    parts = []
    if other_jobs:
        ordered = sorted(other_jobs.values(), key=lambda t: t[0], reverse=True)
        names = '、'.join('%s(%s)' % (jb, dt[5:] if len(dt) == 10 else dt) for dt, jb in ordered[:4])
        if len(ordered) > 4:
            names += '等'
        parts.append('近90天还见过 %d 岗：%s' % (len(ordered), names))
    if unapplied:
        unapplied.sort(key=lambda t: t[0], reverse=True)
        dt, jb, _ = unapplied[0]
        parts.append('曾推荐未投：%s(%s)' % (jb, dt[5:] if len(dt) == 10 else dt))
    if excl:
        excl.sort(key=lambda t: t[0], reverse=True)
        dt, jb, rsn = excl[0]
        rsn_s = ('：%s' % rsn[:40]) if rsn else ''
        parts.append('历史曾排除 %d 次（最近 %s %s%s）' % (len(excl), dt[5:] if len(dt) == 10 else dt, jb, rsn_s))
    if memo:
        note = str(memo.get('note') or '').strip()
        if note:
            parts.append('公司备忘(%s)：%s' % (memo.get('checked_at') or '已核', note[:50]))
    return '｜'.join(parts)


def _review_pending_batches(rev=None):
    rev = rev if rev is not None else load('review.json', {'batches': []})
    return [b for b in rev.get('batches', []) if any(x.get('status') == 'pending' for x in b.get('items', []))]


def cmd_review(args):
    rev = load('review.json', {'batches': []})
    batches = rev.get('batches', [])
    sub = args[0] if args else 'status'
    rest = args[1:]
    if sub == 'status':
        if not batches:
            print('精炼复核记录是空的：先扫完并 save 后会自动生成待复核队列')
            return 0
        shown = 0
        for i, b in enumerate(batches[-10:], max(1, len(batches) - 9)):
            its = b.get('items', [])
            cnt = {k: sum(1 for x in its if x.get('status') == k) for k in REVIEW_STATUSES}
            arch = ('已归档：' + os.path.basename(b['archived'])) if b.get('archived') else '尚未归档 复核.md'
            print('%d. %s · %s（%s，共 %d 条）：待复核 %d、合格 %d、已排除 %d、待定 %d、已投 %d | %s | 结果：%s' % (
                i, PLATFORMS.get(b.get('platform'), b.get('platform')), b.get('tag'), b.get('date'), len(its),
                cnt['pending'], cnt['pass'], cnt['exclude'], cnt['wait_user'], cnt['applied'], arch, os.path.basename(b.get('result', ''))))
            shown += 1
        pend = sum(sum(1 for x in b.get('items', []) if x.get('status') == 'pending') for b in batches)
        if pend:
            print('还有 %d 条待复核岗位：运行 python3 jobscan.py review next 查看下一批。' % pend)
        return 0
    if sub == 'next':
        lim_s, rest = _pop_opt(rest, '--limit')
        plat, rest = _pop_opt(rest, '--platform')
        fn, rest = _pop_opt(rest, '--file')
        limit = int(lim_s) if (lim_s and lim_s.isdigit() and int(lim_s) >= 1) else 20
        rows_out, wait_out = [], []
        for b in batches:
            if plat and b.get('platform') != plat:
                continue
            if fn and os.path.basename(b.get('result', '')) != os.path.basename(fn) and b.get('result') != fn:
                continue
            src = '%s · %s（%s）' % (PLATFORMS.get(b.get('platform'), b.get('platform')), b.get('tag'), os.path.basename(b.get('result', '')))
            for x in b.get('items', []):
                if x.get('status') == 'pending':
                    rows_out.append((b.get('platform'), src, x))
                elif x.get('status') == 'wait_user':
                    wait_out.append((src, x))
        if not rows_out and not wait_out:
            print('没有待复核或待定的岗位')
            return 0
        if rows_out:
            seen_data = load('seen.json', [])
            companies = load('companies.json', [])
            print('待复核岗位（共 %d 条，本次显示前 %d 条）：' % (len(rows_out), min(limit, len(rows_out))))
            for p, src, x in rows_out[:limit]:
                print('- #%d [%s] %s / %s | %s | %s | %s | 来源：%s' % (
                    x.get('seq', 0), x.get('id') or p, x.get('company'), x.get('job'),
                    x.get('salary') or '—', x.get('location') or '—', x.get('link') or '—', src))
                hist = _company_history_line(x.get('company'), x.get('job'), seen_data, batches, companies)
                if hist:
                    print('  ↳ 历史轨迹：' + hist)
        if wait_out:
            print('另有待定岗位（%d 条，如待手机 App 核双休/待查注册资本）：' % len(wait_out))
            for src, x in wait_out[:10]:
                print('- #%d %s / %s（%s）| %s' % (x.get('seq', 0), x.get('company'), x.get('job'), x.get('reason') or '待定', src))
        return 0
    if sub == 'mark':
        fn, rest = _pop_opt(rest, '--file')
        js, rest = _pop_opt(rest, '--json')
        jid, rest = _pop_opt(rest, '--id')
        status, rest = _pop_opt(rest, '--status')
        reason, rest = _pop_opt(rest, '--reason')
        co, rest = _pop_opt(rest, '--company')
        jb, rest = _pop_opt(rest, '--job')
        if rest:
            raise Stop('不认识的参数：' + ' '.join(rest))
        payload = _read_json_arg(fn, js, '复核结论 JSON')
        updates = []
        if payload is not None:
            raw = payload.get('items', [payload]) if isinstance(payload, dict) else payload
            if not isinstance(raw, list):
                raise Stop('复核结论 JSON 需要数组或含 items 数组')
            updates = raw
        elif jid or (co and jb):
            updates = [{'id': jid or '', 'company': co or '', 'job': jb or '', 'status': status, 'reason': reason or ''}]
        else:
            raise Stop('要用 --id 编号 --status 状态，或 --file / --json 批量更新')
        today = datetime.date.today().isoformat()
        changed = 0
        for u in updates:
            if not isinstance(u, dict):
                raise Stop('每条复核结论必须是对象')
            st = str(u.get('status') or '').strip()
            if st not in REVIEW_STATUSES:
                raise Stop('状态只能是 pending、pass、exclude、wait_user、applied，收到：' + st)
            uid = job_id(str(u.get('id') or '')) if u.get('id') else ''
            uplat = u.get('platform') or ''
            uco, ujb = str(u.get('company') or '').strip(), str(u.get('job') or '').strip()
            rsn = str(u.get('reason') or '').strip()
            matched = False
            for b in reversed(batches):
                if uplat and b.get('platform') != uplat:
                    continue
                for x in b.get('items', []):
                    hit_id = uid and x.get('id') == uid
                    hit_name = (not uid) and uco and ujb and co_eq(x.get('company'), uco) and job_key(x.get('job')) == job_key(ujb)
                    if hit_id or hit_name:
                        x['status'] = st
                        x['reason'] = rsn
                        x['updated'] = today
                        matched = True
                        changed += 1
                if matched and uid:
                    break
        if not changed:
            raise Stop('在待复核记录里找不到对应的岗位（先用 review next 看编号）')
        dump('review.json', rev)
        pend = sum(sum(1 for x in b.get('items', []) if x.get('status') == 'pending') for b in batches)
        print('已更新 %d 条复核结论（当前还剩 %d 条待复核）。' % (changed, pend))
        return 0
    if sub == 'jd':
        jid, rest = _pop_opt(rest, '--id')
        co, rest = _pop_opt(rest, '--company')
        jb, rest = _pop_opt(rest, '--job')
        plat, rest = _pop_opt(rest, '--platform')
        txt, rest = _pop_opt(rest, '--text')
        fn, rest = _pop_opt(rest, '--file')
        check_only = '--check-only' in rest
        rest = [a for a in rest if a != '--check-only']
        if rest:
            raise Stop('不认识的参数：' + ' '.join(rest))
        if bool(txt) == bool(fn):
            raise Stop('要传 --text "JD正文" 或 --file JD文件.txt（二选一）')
        if fn:
            try:
                txt = open(fn, encoding='utf-8').read()
            except OSError as err:
                raise Stop('读取 JD 文件失败：' + str(err))
        cleaned = re.sub(r'\s+', ' ', str(txt or '')).strip()[:JD_MAX_STORE]
        if len(_jd_norm(cleaned)) < JD_MIN_LEN:
            raise Stop('JD 内容太短（去掉标点空白后不足 %d 字），无法可靠比对' % JD_MIN_LEN)
        uid = job_id(jid) if jid else ''
        seen = load('seen.json', [])
        target = None
        if uid:
            for e in reversed(seen):
                if e.get('id') == uid and (not plat or e.get('platform') == plat):
                    target = e
                    break
        elif co and jb:
            for e in reversed(seen):
                if (not plat or e.get('platform') == plat) and co_eq(e.get('company'), co) and job_key(e.get('job')) == job_key(jb):
                    target = e
                    break
        if target:
            co = co or target.get('company') or ''
            jb = jb or target.get('job') or ''
            plat = plat or target.get('platform') or ''
        elif uid:
            for b in reversed(batches):
                for x in b.get('items', []):
                    if x.get('id') == uid:
                        co = co or x.get('company') or ''
                        jb = jb or x.get('job') or ''
                        plat = plat or b.get('platform') or ''
                        break
                if co:
                    break
        if not co:
            raise Stop('找不到对应公司：请传 --id 岗位编号（须已 save）或同时传 --company "公司" --job "岗位"')
        hits, compared = [], 0
        for why, entries in (('投过的', load('applied.json', [])), ('看过的', seen)):
            for e in reversed(entries):
                if target is not None and e is target:
                    continue
                if uid and e.get('id') == uid:
                    continue
                if co_eq(e.get('company'), co):
                    if len(_jd_norm(e.get('desc'))) < JD_MIN_LEN:
                        continue
                    compared += 1
                    sim = _jd_sim(cleaned, e.get('desc'))
                    if sim >= JD_SIM_THRESHOLD:
                        ep = e.get('platform')
                        other = ep and plat and ep != plat
                        label = '%s%s「%s」%s' % (
                            why, '（%s）' % PLATFORMS.get(ep, ep) if other else '',
                            e.get('job') or '—', '（%s）' % e['date'] if e.get('date') else '')
                        hits.append((sim, label, e))
        saved = False
        if not check_only and target is not None:
            target['desc'] = cleaned
            dump('seen.json', seen)
            saved = True
        hits.sort(key=lambda x: -x[0])
        if hits:
            print('⚠ 疑似换名重发（同公司 JD 高度相似，已比对 %d 条带 JD 记录）：' % compared)
            shown, seen_lbl = 0, set()
            for sim, label, e in hits:
                if label in seen_lbl or shown >= 5:
                    continue
                seen_lbl.add(label)
                shown += 1
                print('- 相似度 %d%%｜%s｜薪资：%s｜地点：%s' % (
                    int(round(sim * 100)), label, e.get('salary') or '—', e.get('location') or '—'))
            if saved:
                print('已保存本次 JD 摘要到看过记录，供后续比对。')
        else:
            tail = '，已保存本次 JD 摘要供后续比对。' if saved else '。'
            print('未发现同公司高度相似的历史 JD（已比对同公司 %d 条带 JD 记录）%s' % (compared, tail))
        return 0
    if sub == 'archive':
        plat, rest = _pop_opt(rest, '--platform')
        fn, rest = _pop_opt(rest, '--file')
        chk, rest = _pop_opt(rest, '--check')
        dt_str, rest = _pop_opt(rest, '--date')
        if rest:
            raise Stop('不认识的参数：' + ' '.join(rest))
        if plat not in PLATFORMS:
            raise Stop('要写平台：--platform boss 或 --platform zhilian')
        if bool(fn) == bool(chk):
            raise Stop('--file 草稿.md 和 --check 已写文件.md 必须选一个')
        src_path = fn or chk
        try:
            text = open(src_path, encoding='utf-8').read()
        except OSError as err:
            raise Stop('读取复核报告失败：' + str(err))
        missing = []
        if '统计' not in text and '标签' not in text:
            missing.append('各标签统计')
        if '排除' not in text:
            missing.append('排除分组/逐条排除明细')
        if not any(k in text for k in ('合格', '待定', '待核')):
            missing.append('合格或待定/待核清单')
        if missing:
            raise Stop('复核报告内容不完整，缺少：%s（补全后再 archive）' % '、'.join(missing))
        stamp = (dt_str or datetime.date.today().strftime('%Y%m%d')).replace('-', '')
        if not re.fullmatch(r'\d{8}', stamp):
            raise Stop('日期格式要写成 YYYYMMDD，收到：' + stamp)
        os.makedirs(path('results'), exist_ok=True)
        out_path = path('results', '%s_%s_复核.md' % (stamp, plat)) if fn else src_path
        if fn and os.path.realpath(src_path) != os.path.realpath(out_path):
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(text)
        day_iso = '%s-%s-%s' % (stamp[:4], stamp[4:6], stamp[6:8])
        for b in batches:
            if b.get('platform') == plat and (b.get('date') == day_iso or stamp in os.path.basename(b.get('result', ''))):
                b['archived'] = out_path
        dump('review.json', rev)
        print('已校验并归档复核报告：' + out_path)
        return 0
    raise Stop('review 后面只能是 status、next、mark、jd、archive')


# ---------- 用例闸门 ----------
_GATE_RAN = False


def _code_hash():
    """计算主脚本、页面脚本与全部用例的内容指纹，用于跳过未改动时的重复跑测。"""
    h = hashlib.sha256()
    files = [os.path.abspath(__file__)]
    for sub in ('page', 'tests'):
        base = os.path.join(HERE, sub)
        for root, dirs, names in os.walk(base):
            dirs[:] = sorted(d for d in dirs if d != '__pycache__')
            for n in sorted(names):
                if not n.endswith('.pyc'):
                    files.append(os.path.join(root, n))
    for p in sorted(files):
        h.update(os.path.relpath(p, HERE).encode('utf-8') + b'\0')
        with open(p, 'rb') as f:
            h.update(f.read())
        h.update(b'\0')
    return h.hexdigest()


def gate(force=False):
    """跑全部用例（页面脚本 + 本文件，各带错误写法反例）。代码与用例未改且上次已通过时复用指纹；不过就退出，不往下走。"""
    global _GATE_RAN
    if _GATE_RAN and not force:
        return
    stamp = path('.gate_hash')
    sig = _code_hash()
    if not force:
        try:
            with open(stamp, encoding='utf-8') as f:
                if f.read().strip() == sig:
                    _GATE_RAN = True
                    return
        except FileNotFoundError:
            pass
    _GATE_RAN = True
    bad = []
    try:
        r = subprocess.run(['node', os.path.join(HERE, 'tests', 'test_page.js')], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            bad.append('页面脚本用例没过：\n' + (r.stdout + r.stderr).strip()[-3000:])
    except FileNotFoundError:
        bad.append('找不到 node：页面脚本用例要用 Node.js 跑（见 README 安装）')
    sys.path.insert(0, os.path.join(HERE, 'tests'))
    import test_cli
    errs = test_cli.run_all(os.path.abspath(__file__))
    if errs:
        bad.append('命令用例没过：\n' + '\n'.join(errs))
    if bad:
        try:
            if os.path.exists(stamp):
                os.remove(stamp)
        except OSError:
            pass
        print('\n\n'.join(bad))
        print('\n用例没过，命令没有执行。')
        sys.exit(1)
    os.makedirs(data_dir(), exist_ok=True)
    with open(stamp, 'w', encoding='utf-8') as f:
        f.write(sig)


def dispatch(argv):
    if not argv:
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    try:
        if cmd == 'test':
            print('全部用例通过')
            return 0
        fn = {'config': cmd_config, 'block': cmd_block, 'alias': cmd_alias, 'keyword': cmd_keyword, 'watch': cmd_watch,
              'applied': cmd_applied, 'find': cmd_find, 'profile': cmd_profile, 'company': cmd_company, 'review': cmd_review,
              'seen': cmd_seen, 'task': cmd_task, 'inject': cmd_inject, 'save': cmd_save}.get(cmd)
        if not fn:
            raise Stop('不认识的命令：%s（看 python3 jobscan.py 的说明）' % cmd)
        return fn(args)
    except Stop as e:
        print(str(e))
        return 2


def main(argv):
    gate(force=(bool(argv) and argv[0] == 'test'))
    return dispatch(argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
