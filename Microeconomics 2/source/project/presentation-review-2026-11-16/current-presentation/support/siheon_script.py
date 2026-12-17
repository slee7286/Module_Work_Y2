"""Add only Siheon's newly written script to the current reader."""
from pathlib import Path
from html import escape as esc
import json,re

def add_script(page,data,sup,root):
    scripts=json.loads((sup/'siheon-scripts.json').read_text())
    assert [s['physical'] for s in scripts]==list(range(31,38))
    by_number={s['physical']:s for s in data['slides']}
    cards=[];plain=[];total=0
    for i,s in enumerate(scripts,1):
        native=by_number[s['physical']];assert native['title']==s['title'] and native['visible']
        native['speech']=s['speech'];words=len(re.findall(r"\b[\w]+(?:[’'-][\w]+)*\b",s['speech']));s['words']=words;total+=words
        label=f"Siheon {i}/7 · File slide {s['physical']} · Printed {native['printed_label']}"
        cards.append(f'<article class="speech-card" id="siheon-speech-{i}"><p class="caption">{esc(label)}</p><h3>{esc(s["title"])}</h3><p class="cue"><strong>Memory cue:</strong> {esc(s["cue"])}</p><p class="spoken">{esc(s["speech"])}</p><details><summary>Check the matching source slide</summary><img class="script-slide" src="{native["image"]}" width="2000" height="1125" alt="{esc(native["title"],quote=True)}"></details></article>')
        plain.append(label+'\n'+s['title']+'\nMemory cue: '+s['cue']+'\n\n'+s['speech'])
    seconds=round(total/140*60);duration=f'{seconds//60}:{seconds%60:02d}'
    intro=f'<p class="eyebrow">Siheon only · Seven current slides</p><h2>Your speaking script</h2><p>{total} words · approximately {duration} at 140 words per minute, before pauses. This is a planning estimate, not a measured rehearsal. Written for the current deck, not recovered from its empty notes.</p>'
    body=''.join(cards)
    section='<section class="section reading" id="siheon-script">'+intro+'<p><a href="#siheon-speech-1">Start Siheon’s seven-slide script</a></p>'+body+'</section>'
    page=page.replace('<section class="section" id="argument">',section+'<section class="section" id="argument">',1)
    page=page.replace('<a href="#argument">Argument</a>','<a href="#siheon-script">Siheon script</a><a class="optional" href="#argument">Argument</a>',1).replace('<a href="#models">Models</a>','<a class="optional" href="#models">Models</a>',1)
    viewer='<details class="transcript" id="speakerScript" hidden><summary id="speechHeading">Siheon’s speaking script</summary><p id="speechText" class="spoken" style="padding-top:18px"></p><p class="caption"><a href="#siheon-script">All seven Siheon slides, in order</a></p></details>'
    page=page.replace('<div class="browse">',viewer+'<div class="browse">',1)
    extra='.speech-card{border-top:1px solid var(--line);padding:28px 0;margin-top:24px;break-inside:avoid}.speech-card h3{margin-bottom:14px}.speech-card .spoken{font-size:20px;line-height:1.8;max-width:78ch}.cue{color:var(--teal);font-size:15px}.script-slide{display:block;width:100%;height:auto;margin-top:20px}.speech-card details{margin-top:18px}@media(max-width:650px){.speech-card .spoken{font-size:18px;line-height:1.8}}@media print{.speech-card details,.speech-card .cue{display:none}.speech-card .spoken{font-size:12pt;line-height:1.5}.speech-card{padding:12px 0;margin-top:8px}.speech-card h3{font-size:16pt}}'
    page=page.replace('</style>',extra+'</style>',1)
    serialized=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    page=re.sub(r'(<script type="application/json" id="editionData">).*?(</script>)',lambda m:m[1]+serialized+m[2],page,count=1,flags=re.S)
    css=(sup/'reader.css').read_text()+extra+'body{font-size:19px}.script-only{max-width:960px;padding-top:44px;padding-bottom:70px}.script-only h1{font-size:44px}.script-only h2{font-size:30px}'
    standalone='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="generator" content="a6-siheon-script"><title>Siheon — current seven-slide script</title><style>'+css+'</style></head><body><main class="wrap script-only"><p class="caption"><a href="index.html#siheon-script">Back to the presentation reader</a></p><h1>Siheon’s speaking script</h1>'+intro+body+'</main></body></html>'
    standalone=standalone.replace('<h2>Your speaking script</h2>','')
    (root/'siheon-script.html').write_text(standalone)
    (root/'Siheon - Current Script.txt').write_text('SIHEON — CURRENT SEVEN-SLIDE SCRIPT\n'+f'{total} words; approximately {duration} at 140 words/minute, before pauses. Not a measured rehearsal.\nSource: '+data['filename']+'\n\n'+'\n\n---\n\n'.join(plain)+'\n')
    (sup/'siheon-script-receipt.json').write_text(json.dumps({'physical_slides':[s['physical'] for s in scripts],'source_titles_match':True,'words':total,'planned_seconds_at_140_wpm':seconds,'speaker':'Siheon','html':str(root/'siheon-script.html'),'text':str(root/'Siheon - Current Script.txt')},indent=2))
    print(f'Siheon script: seven slides, {total} words, planned {duration} at 140 wpm.')
    return page
