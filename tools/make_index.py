# build.py -> data.json, 이 스크립트 -> index.html (템플릿에 압축 데이터 삽입)
import json
d = json.load(open('data.json', encoding='utf-8'))
for s in d['series']:
    if s['id'] in ('dainers', 'coreano'):
        s['gen'] = s['id']
        if s['id'] == 'coreano':
            s['sizes'] = [e['files'][0]['mb'] for e in s['episodes']]
        s['episodes'] = [] if s['id'] == 'coreano' else [e['key'] for e in s['episodes']]
        s['folder'] = 'GitHub yalli2/' + ('coreano_basico/video' if s['id'] == 'coreano' else 'dainers_club/newsletters')
        continue
    folders = sorted({f['path'].rsplit('\\', 1)[0] for e in s['episodes'] for f in e['files']})
    s['folder'] = folders[0] if len(folders) == 1 else ' · '.join(folders)
    for e in s['episodes']:
        e['files'] = [[f['name'], f['mb'], f['dur'], f['date'][:16], f['path'].rsplit('\\', 1)[0]] for f in e['files']]
t = open('template.html', encoding='utf-8').read()
data = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
open('../index.html', 'w', encoding='utf-8').write(t.replace('__DATA__', data))
