#!/usr/bin/env python3
"""Offline, stdlib-only validation for a task metrics JSON record."""
import json, sys, pathlib, datetime

def validate(data):
    errors=[]
    for k in ('schema_version','task_id','issues','issue_source','branch','status','design_questions','design_question_count'):
        if k not in data: errors.append('missing '+k)
    if not isinstance(data.get('issues'),list) or not data.get('issues'): errors.append('issues must be a nonempty list')
    if data.get('design_question_count') != len(data.get('design_questions',[]) if isinstance(data.get('design_questions'),list) else []): errors.append('design_question_count mismatch')
    for k in ('human_estimate_hours','agent_elapsed_seconds','tokens_input','tokens_output','tokens_total','human_review_minutes','human_rework_minutes'):
        v=data.get(k)
        if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or v<0): errors.append(k+' must be nonnegative number or null')
    for k in ('agent_started_at_utc','agent_finished_at_utc'):
        v=data.get(k)
        if v:
            try:
                dt=datetime.datetime.fromisoformat(v.replace('Z','+00:00'))
                if dt.tzinfo is None or dt.utcoffset()!=datetime.timedelta(0): errors.append(k+' must be UTC')
            except (ValueError,TypeError): errors.append(k+' must be ISO 8601 UTC')
    if data.get('status') in ('in_progress','ready_for_test','in_review_test','done') and not data.get('branch'): errors.append('active branch required after start')
    if data.get('status') in ('in_progress','ready_for_test','in_review_test','done') and not data.get('human_ready_approval'): errors.append('human readiness approval reference required after start')
    active = data.get('status') in ('in_progress','ready_for_test','in_review_test','done')
    if active:
        for field in ('design_path','plan_path'):
            if not data.get(field): errors.append(field+' required after implementation start')
        if data.get('plan_review_mode') not in ('human_review_required','pre_authorised_execution'):
            errors.append('invalid plan_review_mode')
        if not data.get('plan_approval_reference'):
            errors.append('plan review/authorisation evidence required after start')
    if not isinstance(data.get('approved_plan_deviations',[]),list): errors.append('approved_plan_deviations must be a list')
    for k,v in data.items():
        if v=='REPLACE-ME' or (isinstance(v,list) and 'REPLACE-ME' in v): errors.append(k+' still contains the REPLACE-ME placeholder; enter the real value')
    if isinstance(data.get('design_questions'),list):
        for i,q in enumerate(data['design_questions']):
            if not isinstance(q,dict) or not q.get('question'): errors.append('design_questions[%d] missing question'%i)
    return errors

SCRIPT_NAME = 'validate_metrics.py'
RULE = '=' * 68
SCHEMA_HINT = 'See docs/agent-metrics/SCHEMA.md for field definitions and docs/templates/task-metrics.json for a blank record.'


def banner(path_text):
    print(RULE)
    print(' Agentic SDLC Starter Kit | ' + SCRIPT_NAME)
    print(' Validate a task metrics record (docs/agent-metrics/<TICKET-ID>.json)')
    if path_text:
        print(' File: ' + path_text)
    print(RULE)


def fail_usage(message, tip):
    print('ERROR: ' + message)
    print()
    print('RESULT: FAIL - nothing was validated.')
    print('Tip: ' + tip)
    return 2


def main():
    if len(sys.argv) != 2:
        banner('')
        print('Usage: python scripts/' + SCRIPT_NAME + ' <record.json>')
        print('Example: python scripts/' + SCRIPT_NAME + ' docs/agent-metrics/PROJ-123.json')
        print('Try it on the shipped example: python scripts/' + SCRIPT_NAME + ' docs/examples/DEMO-123-metrics.json')
        return 2
    arg = sys.argv[1]
    path = pathlib.Path(arg)
    banner(arg)
    if '<' in arg or '>' in arg:
        return fail_usage('"' + arg + '" is a placeholder, not a real file name.',
                          'replace <TICKET-ID> with your ticket id, for example docs/agent-metrics/PROJ-123.json')
    print('[1/3] Reading the file ...')
    if path.is_dir():
        return fail_usage('this is a folder, not a metrics record: ' + arg, 'pass the path of one .json record')
    if not path.is_file():
        return fail_usage('file not found: ' + arg,
                          'records live in docs/agent-metrics/<TICKET-ID>.json; check the ticket id and that you run '
                          'this from the repository root. To try the script first, use docs/examples/DEMO-123-metrics.json')
    try:
        raw = path.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeDecodeError) as e:
        return fail_usage('cannot read ' + arg + ': ' + str(e), 'save the file as UTF-8 text')
    print('[2/3] Parsing JSON ...')
    try:
        data = json.loads(raw)
    except ValueError as e:
        return fail_usage('not valid JSON: ' + str(e), 'fix the syntax near the reported line and column')
    if not isinstance(data, dict):
        return fail_usage('the record must be a JSON object { ... }, found ' + type(data).__name__,
                          'start from docs/templates/task-metrics.json')
    print('[3/3] Checking structure and governance rules ...')
    errors = validate(data)
    print()
    if errors:
        print('ERRORS (' + str(len(errors)) + ') - fix each field, then run this check again')
        for e in errors:
            print('  x ERROR: ' + e)
        print()
        print('RESULT: FAIL - ' + str(len(errors)) + ' problem(s) in ' + arg + '.')
        print('Tip: ' + SCHEMA_HINT)
        return 1
    print('RESULT: PASS - ' + arg + ' is a valid task metrics record.')
    return 0
if __name__=='__main__':sys.exit(main())
