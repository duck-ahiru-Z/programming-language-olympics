#!/usr/bin/env python3
"""Linux process benchmark; Python standard library only."""
import argparse, collections, csv, datetime, fcntl, hashlib, json, math, os, platform, random, re, shutil, signal, statistics, subprocess, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SPEC=json.loads((ROOT/'competition.json').read_text())
ENV={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'HOME':str(ROOT/'build'/'home'),'TMPDIR':str(ROOT/'build'/'tmp'),'LC_ALL':'C','TZ':'UTC','GOMAXPROCS':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','PYTHONHASHSEED':'0','GOTOOLCHAIN':'local'}
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2,sort_keys=True); f.write('\n'); f.flush(); os.fsync(f.fileno()); tmp=f.name
    try: os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def expected(event,n):
    if event=='startup': return 42
    if event=='integer':
        a,b,x=251,17,1
        while n:
            if n&1: x=(a*x+b)%65521
            a,b=a*a%65521,(a*b+b)%65521; n//=2
        return x
    if event=='gcd': return sum(math.gcd(i*73%65521+1,i*97%65521+1) for i in range(1,n+1))
    if event=='sieve': return {10000:1229,100000:9592,1000000:78498}[n]
    raise ValueError(event)
def execute(cmd,timeout,memory_mib=None,cgroup=None):
    start=time.perf_counter_ns()
    try:
        limit=None
        if memory_mib is not None or cgroup is not None:
            def limit():
                if cgroup is not None:
                    (cgroup/'cgroup.procs').write_text(str(os.getpid()))
                if memory_mib is not None:
                    import resource
                    resource.setrlimit(resource.RLIMIT_AS,(memory_mib*1024**2,memory_mib*1024**2))
        p=subprocess.Popen(cmd,cwd=ROOT,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limit)
    except (OSError, subprocess.SubprocessError) as exc:
        return dict(returncode=127,timeout=False,wall_ns=time.perf_counter_ns()-start,stdout='',stderr=str(exc))
    expired=False
    try: out,err=p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        expired=True
        if cgroup is not None:
            try: (cgroup/'cgroup.kill').write_text('1')
            except OSError: pass
        try: os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        out,err=p.communicate()
    except BaseException:
        if cgroup is not None:
            try: (cgroup/'cgroup.kill').write_text('1')
            except OSError: pass
        try: os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        p.communicate(); raise
    return dict(returncode=p.returncode,timeout=expired,wall_ns=time.perf_counter_ns()-start,stdout=out.decode('utf-8','replace'),stderr=err.decode('utf-8','replace'))
def snapshot():
    result={'loadavg':list(os.getloadavg()), 'available_cpu_count':len(os.sched_getaffinity(0))}
    for line in Path('/proc/meminfo').read_text().splitlines():
        k=line.split(':')[0]
        if k in ('MemTotal','MemAvailable','SwapTotal','SwapFree'): result[k+'_kib']=int(line.split()[1])
    return result
def measure(cmd,want,timeout,cpu,memory_mib=None,cgroup_root=None,cgroup_memory_mib=None):
    before=snapshot()
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'time.txt'
        group=None
        peak=None
        oom=None
        try:
            if cgroup_root is not None:
                group=Path(tempfile.mkdtemp(prefix='olympics-',dir=cgroup_root))
                if not (group/'memory.peak').exists() or not (group/'cgroup.kill').exists():
                    raise RuntimeError('delegated cgroup v2 memory.peak and cgroup.kill required')
                if cgroup_memory_mib is not None:
                    (group/'memory.max').write_text(str(cgroup_memory_mib*1024**2))
            r=execute(['taskset','-c',str(cpu),'/usr/bin/time','-q','-f','%M %U %S %F %R','-o',str(p),'--',*cmd],timeout,memory_mib,group)
            if group is not None:
                peak=int((group/'memory.peak').read_text())
                oom=dict(line.split() for line in (group/'memory.events').read_text().splitlines()).get('oom_kill')
            raw=p.read_text().strip() if p.exists() else ''
        finally:
            if group is not None:
                try: (group/'cgroup.kill').write_text('1')
                except OSError: pass
                for attempt in range(50):
                    try: group.rmdir(); break
                    except OSError:
                        if attempt==49: raise
                        time.sleep(0.02)
    metrics=None
    try:
        rss,user,system,major,minor=raw.split()
        metrics=dict(max_rss_kib=int(rss),user_cpu_s=float(user),system_cpu_s=float(system),major_faults=int(major),minor_faults=int(minor))
    except ValueError: pass
    if metrics is not None and peak is not None:
        metrics.update(cgroup_memory_peak_bytes=peak,cgroup_oom_kills=int(oom or 0))
    output_meta={'stdout_bytes':len(r['stdout'].encode()),'stdout_sha256':sha(r['stdout'].encode()),'stderr_bytes':len(r['stderr'].encode()),'stderr_sha256':sha(r['stderr'].encode())}
    if oom and int(oom)>0: status='cgroup_oom'
    elif r['timeout']: status='timeout'
    elif r['returncode']!=0: status='runtime_error'
    elif (r['stdout'] != '' if want == '' else r['stdout'] != f'{want}\n'): status='wrong_answer'
    elif metrics is None: status='measurement_error'
    else: status='ok'
    r.pop('stdout'); r.pop('stderr')
    return dict(**r,**output_meta,status=status,metrics=metrics,expected=str(want),before=before,after=snapshot(),finished_at=now())
def versions(lang):
    data=[]
    for cmd in lang['versions']:
        if not shutil.which(cmd[0]): return None
        r=execute(cmd,15)
        if r['timeout'] or r['returncode']!=0: return None
        output=(r['stdout']+r['stderr']).strip().replace(str(ROOT),'<repo>').replace(str(Path.home()),'<home>')
        output=re.sub(r'/(?:home|Users|root)/[^\s]+','<path>',output)[:8192]
        data.append(dict(command=cmd,output=output))
    return data
def host(cpu):
    s=snapshot()
    cpu_match=re.search(r'^model name\s*:\s*(.*)$',Path('/proc/cpuinfo').read_text(),re.M)
    os_info={}
    for line in Path('/etc/os-release').read_text().splitlines():
        if '=' in line:
            key,value=line.split('=',1)
            if key in ('ID','VERSION_ID','PRETTY_NAME'): os_info[key.lower()]=value.strip().strip('"')
    # Keep reproducibility-relevant platform facts; omit host name, user paths and IDs.
    return dict(kernel=platform.release(),arch=platform.machine(),cpu_model=cpu_match.group(1) if cpu_match else None,os=os_info,is_wsl='microsoft' in platform.release().lower(),available_cpu_count=len(os.sched_getaffinity(0)),selected_cpu=cpu,mem_total_kib=s['MemTotal_kib'],swap_total_kib=s['SwapTotal_kib'])
REVIEW_FILES = ('src/championship.json','src/championship_algorithms.json',
                'src/championship_codegen.py','src/championship_impl.py',
                'src/independent_oracle.py','src/oracle_vectors.json',
                'src/extended_oracle.py','scripts/check-full-oracles.py')

def ranking_review(hashes, championship):
    """Require explicit review of the exact source and oracle versions."""
    vectors=json.loads((ROOT/'src/oracle_vectors.json').read_text())
    policy=json.loads((ROOT/'src/ranking_policy.json').read_text())
    result={}
    for event in json.loads((ROOT/'src/championship.json').read_text())['events']:
        reasons=[]
        if not championship: reasons.append('not_formal_championship')
        if len(vectors.get(event,{}))<2: reasons.append('independent_oracle_insufficient')
        reviewed=policy.get('reviewed_events',{}).get(event,{})
        required_hashes={path:digest for path,digest in hashes.items() if path!='src/ranking_policy.json'}
        if policy.get('approved') is not True or not all(path in required_hashes for path in REVIEW_FILES) or reviewed!=required_hashes:
            reasons.append('oracle_review_not_approved_for_sources')
        result[event]=reasons
    return result

def summary(out):
    groups=collections.defaultdict(list)
    for p in sorted((out/'trials').glob('*.json')):
        r=json.loads(p.read_text()); groups[(r['event'],r['size'],r['language'])].append(r)
    rows=[]; manifest=json.loads((out/'manifest.json').read_text()); planned=manifest['rounds']
    for (event,size,lang),items in sorted(groups.items()):
        measured=[i for i in items if i['phase']=='measure']; ok=[i for i in measured if i['status']=='ok']; warmup=[i for i in items if i['phase']=='warmup']
        reasons=list(manifest.get('ranking_review',{}).get(event,['ranking_review_missing']))
        if not manifest['division'].startswith('championship') and 'not_formal_championship' not in reasons: reasons.append('not_formal_championship')
        if manifest.get('environment_id','unspecified')=='unspecified': reasons.append('environment_id_missing')
        if planned<5: reasons.append('too_few_rounds')
        if manifest['smoke']: reasons.append('smoke_run')
        if len(warmup)!=1 or warmup[0]['status']!='ok': reasons.append('warmup_missing_or_failed')
        if len(measured)!=planned or {i['round'] for i in measured}!=set(range(planned)): reasons.append('incomplete_rounds')
        if any(i['status']!='ok' for i in measured): reasons.append('trial_failure')
        row=dict(event=event,size=size,language=lang,attempts=len(measured),ok=len(ok),failures=json.dumps(dict(collections.Counter(i['status'] for i in measured if i['status']!='ok')),sort_keys=True),median_wall_ms='',min_wall_ms='',max_wall_ms='',median_rss_kib='',max_rss_kib='',rank_eligible=not reasons,rank_exclusion_reasons=json.dumps(reasons,ensure_ascii=False))
        if ok:
            times=[i['wall_ns']/1e6 for i in ok]; rss=[i['metrics']['max_rss_kib'] for i in ok]
            row.update(median_wall_ms=statistics.median(times),min_wall_ms=min(times),max_wall_ms=max(times),median_rss_kib=statistics.median(rss),max_rss_kib=max(rss))
        rows.append(row)
    if rows:
        target=out/'summary.csv'; target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w',newline='',encoding='utf-8',dir=target.parent,delete=False) as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows); f.flush(); os.fsync(f.fileno()); tmp=f.name
        try: os.replace(tmp,target)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True); ap.add_argument('--rounds',type=int,default=5); ap.add_argument('--timeout',type=float,default=15); ap.add_argument('--max-runtime',type=float,default=43200); ap.add_argument('--seed',type=int,default=20261209); ap.add_argument('--cpu',type=int); ap.add_argument('--sizes',action='append',default=[],metavar='EVENT=N,N'); ap.add_argument('--environment-id',default='unspecified'); ap.add_argument('--memory-mib',type=int); ap.add_argument('--cgroup-root',type=Path); ap.add_argument('--cgroup-memory-mib',type=int); ap.add_argument('--estimate-from',type=Path); ap.add_argument('--languages',nargs='+',choices=list(SPEC['languages']),default=list(SPEC['languages'])); ap.add_argument('--events',nargs='+',choices=list(SPEC['events']),default=list(SPEC['events'])); ap.add_argument('--smoke',action='store_true'); ap.add_argument('--resume',action='store_true'); ap.add_argument('--stop-file',type=Path); args=ap.parse_args()
    if platform.system()!='Linux' or not shutil.which('taskset') or not Path('/usr/bin/time').is_file(): ap.error('Linux, taskset, GNU time required')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',args.environment_id): ap.error('invalid environment id')
    if args.cgroup_memory_mib is not None and (args.cgroup_root is None or args.cgroup_memory_mib<32): ap.error('cgroup-memory-mib requires a delegated root and at least 32 MiB')
    if args.cgroup_root is not None and not (args.cgroup_root/'cgroup.controllers').is_file(): ap.error('cgroup-root must be an existing delegated cgroup v2 directory')
    if args.cgroup_root is not None:
        args.cgroup_root=args.cgroup_root.resolve()
        try:
            probe=Path(tempfile.mkdtemp(prefix='olympics-probe-',dir=args.cgroup_root))
            try:
                if not (probe/'memory.peak').is_file() or not (probe/'cgroup.kill').is_file():
                    raise OSError('memory controller or cgroup.kill unavailable')
                if args.cgroup_memory_mib is not None: (probe/'memory.max').write_text(str(args.cgroup_memory_mib*1024**2))
            finally: probe.rmdir()
        except OSError as exc: ap.error('cgroup delegation unavailable: '+str(exc))
    if args.memory_mib is not None and args.memory_mib<32: ap.error('memory-mib must be at least 32')
    if not 1<=args.rounds<=30 or not 0<args.timeout<=120: ap.error('rounds 1..30, timeout 0..120')
    if not 60<=args.max_runtime<=604800: ap.error('max-runtime must be 60..604800 seconds')
    if len(set(args.languages))!=len(args.languages) or len(set(args.events))!=len(args.events): ap.error('duplicate selection')
    (ROOT/'build'/'home').mkdir(parents=True,exist_ok=True); (ROOT/'build'/'tmp').mkdir(parents=True,exist_ok=True)
    lock=(ROOT/'build'/'runner.lock').open('a')
    try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError: ap.error('another runner is active in this checkout')
    cpu=min(os.sched_getaffinity(0)) if args.cpu is None else args.cpu
    if cpu not in os.sched_getaffinity(0): ap.error('CPU not available')
    run_started=time.monotonic()
    deadline=run_started+args.max_runtime
    out=args.out.resolve(); mp=out/'manifest.json'
    if args.resume and not mp.is_file(): ap.error('resume manifest not found')
    if args.resume!=mp.exists(): ap.error('use new output directory or --resume for existing session')
    if not args.resume and out.exists() and any(out.iterdir()): ap.error('output directory must be empty')
    out.mkdir(parents=True,exist_ok=True)
    langs={k:SPEC['languages'][k] for k in args.languages}; events={k:SPEC['events'][k][:1] if args.smoke else SPEC['events'][k] for k in args.events}
    selected_sizes=set()
    for selection in args.sizes:
        try:
            event, raw=selection.split('=',1)
            sizes=[int(x) for x in raw.split(',')]
            if event not in events or event in selected_sizes or not sizes or len(set(sizes))!=len(sizes) or not set(sizes)<=set(events[event]): raise ValueError()
            events[event]=sizes; selected_sizes.add(event)
        except ValueError: ap.error('sizes must select registered values for a selected event: EVENT=N,N')
    attempts=len(langs)*sum(len(v) for v in events.values())*(args.rounds+1)
    estimate=attempts*args.timeout+600*sum('build' in v for v in langs.values())+15*sum(len(v['versions']) for v in langs.values())+5*args.timeout
    print(f'Plan: {len(langs)} runtimes, {len(events)} events, {sum(len(v) for v in events.values())} event-size cases, {args.rounds} measured rounds + warmup = {attempts} attempts; timeout ceiling about {estimate/3600:.1f} hours; configured runtime cap {args.max_runtime/3600:.1f} hours.',flush=True)
    if estimate>args.max_runtime and not args.estimate_from: ap.error(f'estimated worst-case duration exceeds --max-runtime; increase cap, reduce scope or supply --estimate-from (estimate {estimate:.0f}s)')
    paths=[ROOT/'runner.py',ROOT/'competition.json',ROOT/'championship.py',*sorted((ROOT/'src').glob('*')), *sorted((ROOT/'scripts').glob('*.py')), *sorted((ROOT/'scripts').glob('*.sh'))]
    manifest=dict(schema=1,smoke=args.smoke,division=SPEC['division'],rounds=args.rounds,seed=args.seed,timeout_s=args.timeout,max_runtime_s=args.max_runtime,languages=langs,events=events,language_order=args.languages,event_order=args.events,host=host(cpu),environment_id=args.environment_id,memory_limit_mib=args.memory_mib,cgroup_enabled=args.cgroup_root is not None,cgroup_memory_mib=args.cgroup_memory_mib,source_hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths if p.is_file()},versions={k:versions(v) for k,v in langs.items()},metric='external monotonic wall time including taskset and GNU time; GNU time max RSS KiB is a per-process high-water mark, not whole-tree or WSL-wide memory',warmup='one fresh process per case',env_overrides={k:ENV[k] for k in ('LC_ALL','TZ','GOMAXPROCS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','PYTHONHASHSEED','GOTOOLCHAIN')},privacy='No host name, user name, home path, boot ID, or environment dump is recorded. Review raw child output before any public release.')
    if args.estimate_from:
        try:
            prior=json.loads((args.estimate_from/'manifest.json').read_text())
            for key in ('host','source_hashes','environment_id','memory_limit_mib','cgroup_enabled','cgroup_memory_mib'):
                if prior.get(key)!=manifest.get(key): raise ValueError('estimate source differs: '+key)
            if any(prior.get('versions',{}).get(k)!=v for k,v in manifest['versions'].items()): raise ValueError('estimate source differs: versions')
            samples=collections.defaultdict(list)
            for file in (args.estimate_from/'trials').glob('*.json'):
                trial=json.loads(file.read_text())
                if trial.get('status')=='ok' and trial.get('phase')=='measure':
                    samples[(trial['language'],trial['event'],trial['size'])].append(trial['wall_ns']/1e9)
            if not samples: raise ValueError('no successful measured samples')
            total=0.0; missing=0
            for language in langs:
                for event, sizes in events.items():
                    for size in sizes:
                        values=samples.get((language,event,size))
                        if values: total+=min(args.timeout,statistics.median(values))*(args.rounds+1)
                        else: total+=args.timeout*(args.rounds+1); missing+=1
            print(f'Observed estimate: {total:.1f}s execution only; {missing} unmatched cases use timeout. Build time excluded.',flush=True)
            if total>args.max_runtime: ap.error('observed estimate exceeds runtime cap')
        except (OSError, ValueError, KeyError) as exc: ap.error(str(exc))
    manifest['ranking_review']=ranking_review(manifest['source_hashes'],SPEC['division'].startswith('championship')) if (ROOT/'src/ranking_policy.json').is_file() else {}
    if args.resume:
        old=json.loads(mp.read_text()); old.pop('started_at',None); old.pop('max_runtime_s',None)
        comparable=dict(manifest); comparable.pop('max_runtime_s',None)
        if old!=comparable: ap.error('environment/config/source differs; start a new session')
    else: atomic(mp,dict(**manifest,started_at=now()))
    def stop_requested():
        if args.stop_file and args.stop_file.exists():
            print('Stop requested; completed trials are saved. Resume with the same configuration.',flush=True)
            return True
        return False
    if stop_requested(): return 0
    (ROOT/'build').mkdir(exist_ok=True); states={}
    for name,lang in langs.items():
        if stop_requested(): return 0
        if manifest['versions'][name] is None: states[name]='missing_tool'; continue
        if 'build' in lang:
            remaining=deadline-time.monotonic()
            if remaining<=0: print('Runtime cap reached before build.',flush=True); return 3
            print('Build:',name,flush=True); r=execute(lang['build'],min(600,remaining)); log={k:v for k,v in r.items() if k not in ('stdout','stderr')}; log.update(stdout_bytes=len(r['stdout'].encode()),stdout_sha256=sha(r['stdout'].encode()),stderr_bytes=len(r['stderr'].encode()),stderr_sha256=sha(r['stderr'].encode())); atomic(out/'build_logs'/f'{name}.json',log)
            if r['timeout'] or r['returncode']!=0: states[name]='build_error'; continue
        states[name]='ready'
    atomic(out/'build_status.json',states)
    for i in range(5):
        path=out/'calibration'/f'empty-{i}.json'
        if not path.exists(): atomic(path,measure(['/bin/true'],'',min(args.timeout,max(0.01,deadline-time.monotonic())),cpu,args.memory_mib,args.cgroup_root,args.cgroup_memory_mib))
    rng=random.Random(args.seed); blocks=[(e,n) for e,sizes in events.items() for n in sizes]; rng.shuffle(blocks)
    try:
        for event,n in blocks:
            want=expected(event,n)
            for rnd in range(-1,args.rounds):
                order=list(langs); rng.shuffle(order)
                for pos,name in enumerate(order):
                    if stop_requested(): return 0
                    if time.monotonic()-run_started>=args.max_runtime:
                        print('Runtime cap reached; results saved. Resume with the same manifest and a larger --max-runtime.',flush=True); return 3
                    phase='warmup' if rnd==-1 else 'measure'; path=out/'trials'/f'{event}--{n}--{name}--{rnd}.json'
                    if path.exists(): continue
                    cmd=[*langs[name]['run'],event,str(n)]; record=dict(event=event,size=n,language=name,round=rnd,phase=phase,order=pos,command=cmd)
                    if states[name]!='ready': r=dict(status=states[name],finished_at=now())
                    else:
                        if snapshot()['MemAvailable_kib']<256*1024: print('Low memory: stop and resume later.',flush=True); return 3
                        r=measure(cmd,want,min(args.timeout,max(0.01,deadline-time.monotonic())),cpu,args.memory_mib,args.cgroup_root,args.cgroup_memory_mib)
                    atomic(path,dict(**record,**r)); print(f'{event}/{n} {name} {phase} {rnd}: {r["status"]}',flush=True)
    finally: summary(out)
    return 0
if __name__=='__main__': raise SystemExit(main())
