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
    if isinstance(data.get('design_questions'),list):
        for i,q in enumerate(data['design_questions']):
            if not isinstance(q,dict) or not q.get('question'): errors.append('design_questions[%d] missing question'%i)
    return errors

def main():
    if len(sys.argv)!=2: print('Usage: python scripts/validate_metrics.py <record.json>');return 2
    try: data=json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
    except (OSError,ValueError) as e: print('ERROR:',e);return 2
    errors=validate(data)
    if errors:
        for e in errors: print('ERROR:',e)
        return 1
    print('PASS: task metrics structural checks');return 0
if __name__=='__main__':sys.exit(main())
