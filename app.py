import streamlit as st
import pandas as pd
import json, io, html
from pathlib import Path

st.set_page_config(page_title='Situation des notaires', layout='wide')
COLS=['Notaire','Dossiers','Prix de vente','Avances HV','Quotités','Chèques encaissés','Chèques payés','Reste à encaisser']
DEFAULT=Path(__file__).with_name('SITUATION NOTAIRE.xlsx')
def load_excel(file):
    b=pd.read_excel(file,sheet_name='Base dossiers').dropna(subset=['Titre foncier'])
    if hasattr(file, 'seek'): file.seek(0)
    f=pd.read_excel(file,sheet_name='Flux notaires').dropna(subset=['Notaire','Nature du flux'])
    if b['Titre foncier'].duplicated().any(): raise ValueError('Titres fonciers en double')
    out=[]
    for n in sorted(set(b.Notaire)|set(f.Notaire)):
        x=b[b.Notaire==n]; y=f[f.Notaire==n]
        def flux(label): return float(y.loc[y['Nature du flux'].str.strip().str.casefold()==label.casefold(),'Montant DH'].sum())
        out.append([n,len(x),float(x['Prix de vente'].sum()),float(x['Avances HV'].sum()),float(x['Quotité'].sum()),flux('Encaissé'),flux('Payé société'),flux('À récupérer')])
    return pd.DataFrame(out,columns=COLS)

def valid(d):
    d=d[COLS].copy(); d['Notaire']=d.Notaire.astype(str).str.strip()
    if d.empty or d.Notaire.duplicated().any() or (d.Notaire=='').any(): raise ValueError('Notaires uniques et obligatoires.')
    for c in COLS[1:]: d[c]=pd.to_numeric(d[c],errors='raise')
    if d[COLS[1:]].isna().any().any() or (d[COLS[1:]]<0).any().any(): raise ValueError('Montants numériques positifs ou nuls obligatoires.')
    if (d.Dossiers%1!=0).any() or (d['Avances HV']>d['Prix de vente']).any(): raise ValueError('Vérifier les dossiers et avances.')
    return d

# Le classeur GitHub est la source de référence. Aucune lecture Supabase.
import hashlib
from datetime import datetime, timezone
try:
    raw = DEFAULT.read_bytes()
    signature = hashlib.sha256(raw).hexdigest()
    reference = valid(load_excel(io.BytesIO(raw)))
    if st.session_state.get('excel_signature') != signature:
        st.session_state.pop('saved_data', None)
        st.session_state['excel_signature'] = signature
        st.session_state['revision'] = st.session_state.get('revision', 0) + 1
    df = st.session_state.get('saved_data', reference).copy()
    stamp = datetime.fromtimestamp(DEFAULT.stat().st_mtime, timezone.utc).strftime('%d/%m/%Y %H:%M UTC')
except Exception as e:
    st.error('Impossible de charger le classeur GitHub : '+str(e)); st.stop()

def save(d):
    st.session_state['saved_data'] = d.copy()

role='RAF'
with st.sidebar:
    st.caption('Accès libre : consultation et modification')
    if st.button('Recharger le fichier Excel GitHub'):
        st.session_state.pop('saved_data', None)
        st.session_state['revision'] = st.session_state.get('revision', 0) + 1
        st.rerun()
    st.caption('Empreinte Excel : '+signature[:12])
    st.info('Excel GitHub = référence permanente. Les modifications dans cette session sont temporaires et non partagées.')
    if 'saved_data' in st.session_state:
        st.warning('Affichage des modifications temporaires de cette session.')
st.title('Situation des notaires')
st.caption('Direction financière · Présidence | DH | '+'Fichier serveur : '+stamp)
if role=='RAF':
    with st.expander('Modifier les données (RAF)'):
        up=st.file_uploader('Importer le classeur Excel actualisé (Base dossiers et Flux notaires)',type=['xlsx'], key='upload_'+str(st.session_state.get('revision',0)))
        st.download_button('Télécharger le classeur Excel de référence', DEFAULT.read_bytes(), DEFAULT.name, mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        try: draft=load_excel(up) if up else df
        except Exception as e: st.error(str(e)); draft=df; up=None
        with st.form('edit_'+str(st.session_state.get('revision',0))):
            edited=st.data_editor(draft,num_rows='dynamic',hide_index=True,use_container_width=True)
            confirm=st.checkbox('Je confirme les modifications temporaires de cette session.')
            submit=st.form_submit_button('Appliquer dans cette session')
        if submit:
            try:
                if not confirm: raise ValueError('Confirmer avant enregistrement.')
                save(valid(edited)); st.rerun()
            except Exception as e: st.error(str(e))
def calc(d):
    d=d.copy(); d['Reliquat']=d['Prix de vente']-d['Avances HV']; d['Reliquat net']=d['Reliquat']-d['Quotités']; d['Net encaissé']=d['Chèques encaissés']-d['Chèques payés']; d['Écart']=d['Reliquat net']-d['Net encaissé']-d['Reste à encaisser']; return d

def fmt(v):
    return f'{v:,.2f}'.replace(',', ' ').replace('.', ',')+' DH'

st.markdown("""<style>
.kpi {border:1px solid #dce5eb;border-left:5px solid var(--accent);border-radius:12px;background:#ffffff;padding:17px 14px;margin:5px 0 12px;min-height:105px;box-shadow:0 3px 9px #102c4410;box-sizing:border-box;}
.kpi-label {font-size:13px;font-weight:650;color:#526477;line-height:1.3;}
.kpi-value {font-size:clamp(17px,1.65vw,27px);font-weight:750;color:var(--accent);line-height:1.35;margin-top:10px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere;}
.section-title {background:#17364e;color:#fff;padding:12px 18px;border-radius:9px;font-size:19px;font-weight:650;margin:18px 0 10px;}
@media(max-width:700px){.kpi-value{font-size:22px;}}
</style>""",unsafe_allow_html=True)

fields=[('Dossiers','Nombre de dossiers','#334e68'),('Prix de vente','Prix de vente','#173f70'),('Avances HV','Avances HV','#34658a'),('Reliquat','Reliquat sur ventes','#34658a'),('Quotités','Quotités de remboursement','#755c9a'),('Chèques encaissés','Chèques encaissés','#13795b'),('Chèques payés','Chèques établis et payés','#a34b38'),('Reste à encaisser','Reste à encaisser','#a36a12')]

def section(name, rows):
    totals=rows.select_dtypes('number').sum()
    st.markdown('<div class="section-title">'+html.escape(name)+'</div>',unsafe_allow_html=True)
    for start in (0,4):
        for col,(key,label,color) in zip(st.columns(4),fields[start:start+4]):
            value=f"{int(totals[key]):,}".replace(',',' ') if key=='Dossiers' else fmt(totals[key])
            col.markdown(f'<div class="kpi" style="--accent:{color}"><div class="kpi-label">{html.escape(label)}</div><div class="kpi-value">{html.escape(value)}</div></div>',unsafe_allow_html=True)
    if abs(totals['Écart'])>0.01:
        st.warning('Écart de contrôle à vérifier : '+fmt(totals['Écart']))

x=calc(df)
choice=st.radio('Afficher',['Tous','Global']+df.Notaire.tolist(),horizontal=True,label_visibility='collapsed')
if choice in ('Tous','Global'): section('SITUATION GLOBALE',x)
for n in df.Notaire.tolist():
    if choice in ('Tous',n): section('NOTAIRE '+str(n),x[x.Notaire==n])
