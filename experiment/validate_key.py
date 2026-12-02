#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_key.py — 机械校验 answer key / review JSON（零第三方依赖）。

用法：
    python validate_key.py <json> [--strict]

检查：
  - 必填字段与枚举值
  - source 是否能在 docs.jsonl 查到
  - quote 是否能在对应 raw 文本里匹配（去标签、反转义、归一化空白后）
  - review 的 key_point_id 是否都能对回 draft，draft 的 key point 是否都有 review item
  - --strict 时，quote 对不上也算错误（默认只警告）

review 的 draft 默认从 keys/review/<task_id>.json 推到 keys/draft/<task_id>.json；
目录结构不同时用 --draft <路径> 指定。

不判断语义对错；语义由校对员/人判断。
"""

import html
import json
import re
import sys
from pathlib import Path

DOCS = Path(r'F:\master-dev\html-wiki\extract\docs.jsonl')
RAW = Path(r'F:\master-dev\dorm-wsl-sytest\tdc-html\raw')

KINDS = {'doc-fact', 'inference', 'suggestion'}
VERDICTS = {'pass', 'fail', 'dispute'}
ACTIONS = {'accept', 'revise', 'drop'}

errors = []
warnings = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load_docs():
    out = {}
    with DOCS.open(encoding='utf-8') as f:
        for line in f:
            d = json.loads(line)
            out[d['rel'].replace('\\', '/')] = d
    return out


def raw_text(doc):
    topic = (doc.get('frontmatter') or {}).get('source_topic')
    if not topic:
        return None
    p = RAW / topic
    if not p.exists():
        p = RAW / doc['rel']
    if not p.exists():
        return None
    s = p.read_text(encoding='utf-8', errors='replace')
    s = re.sub(r'(?is)<(script|style).*?</\1>', ' ', s)
    s = re.sub(r'(?s)<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = s.replace('\u00a0', ' ').replace('\u200b', '')
    return re.sub(r'\s+', ' ', s).strip()


def norm(s):
    return re.sub(r'\s+', ' ', (s or '')).strip()


def check_source_quote(source, quote, docs, strict=False, where=''):
    src = (source or '').replace('\\', '/')
    if not src:
        err(f'{where}: 缺 source')
        return
    doc = docs.get(src)
    if not doc:
        err(f'{where}: source 不在 docs.jsonl：{src}')
        return
    q = norm(quote)
    if not q:
        err(f'{where}: 缺 quote')
        return
    text = raw_text(doc)
    if text is None:
        warn(f'{where}: 找不到 raw 文本，跳过 quote 校验：{src}')
        return
    if q not in text:
        msg = f'{where}: quote 在 raw 中未匹配：{src}'
        (err if strict else warn)(msg)


def check_key(data, docs, strict):
    for k in ('task_id', 'question', 'scope', 'key_points', 'rubric'):
        if k not in data:
            err(f'缺字段：{k}')
    kps = data.get('key_points')
    if not isinstance(kps, list) or not kps:
        err('key_points 必须是非空数组')
        return
    ids = set()
    for i, kp in enumerate(kps, 1):
        where = f'key_points[{i}]'
        if not isinstance(kp, dict):
            err(f'{where}: 不是对象')
            continue
        for k in ('id', 'point', 'kind', 'source', 'quote'):
            if not kp.get(k):
                err(f'{where}: 缺 {k}')
        if kp.get('id'):
            if kp['id'] in ids:
                err(f'{where}: id 重复 {kp["id"]}')
            ids.add(kp['id'])
        if kp.get('kind') and kp['kind'] not in KINDS:
            err(f'{where}: kind 非法 {kp["kind"]}')
        check_source_quote(kp.get('source'), kp.get('quote'), docs, strict, where)
    rubric = data.get('rubric')
    if not isinstance(rubric, list) or not rubric:
        err('rubric 必须是非空数组')
    else:
        for i, r in enumerate(rubric, 1):
            if not isinstance(r, dict):
                err(f'rubric[{i}]: 不是对象')
                continue
            for k in ('criterion', 'points', 'how'):
                if k not in r:
                    err(f'rubric[{i}]: 缺 {k}')


def check_review(data, docs, strict, draft_path):
    for k in ('task_id', 'reviewer_verdict', 'items', 'overall', 'recommended_action'):
        if k not in data:
            err(f'缺字段：{k}')
    if data.get('reviewer_verdict') not in VERDICTS:
        err('reviewer_verdict 非法')
    if data.get('recommended_action') not in ACTIONS:
        err('recommended_action 非法')
    items = data.get('items')
    if not isinstance(items, list) or not items:
        err('items 必须是非空数组')
        return
    for i, it in enumerate(items, 1):
        where = f'items[{i}]'
        if not isinstance(it, dict):
            err(f'{where}: 不是对象')
            continue
        for k in ('key_point_id', 'verdict', 'reason'):
            if not it.get(k):
                err(f'{where}: 缺 {k}')
        if it.get('verdict') and it['verdict'] not in VERDICTS:
            err(f'{where}: verdict 非法 {it["verdict"]}')
        if it.get('source') or it.get('quote'):
            check_source_quote(it.get('source'), it.get('quote'), docs, strict, where)
    for i, d in enumerate(data.get('disputes') or [], 1):
        if not isinstance(d, dict) or not d.get('issue'):
            err(f'disputes[{i}]: 缺 issue')

    check_review_against_draft(data, items, draft_path)


def check_review_against_draft(data, items, draft_path):
    """review 的 key_point_id 必须能对回 draft，draft 的每条也必须被 review。"""
    if draft_path is None:
        err('无法定位 draft：请用 --draft <路径> 指定')
        return
    if not draft_path.exists():
        err(f'找不到对应 draft：{draft_path}')
        return
    try:
        draft = json.loads(draft_path.read_text(encoding='utf-8'))
    except Exception as e:
        err(f'draft 读取失败：{draft_path}（{e}）')
        return
    if not isinstance(draft, dict):
        err(f'draft 顶层不是对象：{draft_path}')
        return

    if draft.get('task_id') != data.get('task_id'):
        err(f"task_id 不一致：review={data.get('task_id')} draft={draft.get('task_id')}")

    kps = draft.get('key_points')
    if not isinstance(kps, list) or not kps:
        err(f'draft 没有有效的 key_points：{draft_path}')
        return
    draft_ids = [kp.get('id') for kp in kps if isinstance(kp, dict) and kp.get('id')]
    draft_idset = set(draft_ids)

    seen = []
    for i, it in enumerate(items, 1):
        if not isinstance(it, dict):
            continue
        kid = it.get('key_point_id')
        if not kid:
            continue
        if kid not in draft_idset:
            err(f'items[{i}]: key_point_id 不在 draft 中：{kid}')
        if kid in seen:
            warn(f'items[{i}]: key_point_id 重复：{kid}')
        seen.append(kid)

    for kid in draft_ids:
        if kid not in seen:
            err(f'draft 的 key point 没有对应 review item：{kid}')

    for i, d in enumerate(data.get('disputes') or [], 1):
        if isinstance(d, dict) and d.get('key_point_id') and d['key_point_id'] not in draft_idset:
            err(f'disputes[{i}]: key_point_id 不在 draft 中：{d["key_point_id"]}')


def main():
    if (sys.stdout.encoding or '').lower().replace('-', '') != 'utf8':
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    path = Path(sys.argv[1])
    args = sys.argv[2:]
    strict = '--strict' in args
    draft_arg = None
    if '--draft' in args:
        i = args.index('--draft')
        if i + 1 >= len(args):
            print('--draft 需要一个路径参数')
            sys.exit(2)
        draft_arg = Path(args[i + 1])
    if not path.exists():
        print(f'文件不存在：{path}')
        sys.exit(2)
    data = json.loads(path.read_text(encoding='utf-8'))
    docs = load_docs()

    if not isinstance(data, dict):
        print('顶层必须是 JSON 对象')
        sys.exit(1)

    if 'key_points' in data:
        kind = 'answer key'
        check_key(data, docs, strict)
    elif 'items' in data:
        kind = 'review'
        if draft_arg is not None:
            draft_path = draft_arg
        elif path.parent.name == 'review':
            draft_path = path.parent.parent / 'draft' / path.name
        else:
            draft_path = None
        check_review(data, docs, strict, draft_path)
    else:
        print('认不出类型：既没有 key_points，也没有 items')
        sys.exit(1)

    if path.stem != data.get('task_id'):
        warn(f'文件名 {path.stem} 与 task_id {data.get("task_id")} 不一致')

    print(f'== {kind} · {path.name} ==')
    if warnings:
        print(f'警告 {len(warnings)} 条：')
        for x in warnings:
            print('  !', x)
    if errors:
        print(f'错误 {len(errors)} 条：')
        for x in errors:
            print('  x', x)
        sys.exit(1)
    print('✅ 机械校验通过' + ('（strict）' if strict else ''))


if __name__ == '__main__':
    main()
