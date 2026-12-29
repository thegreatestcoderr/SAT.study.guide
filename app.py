import os
import time
import hashlib
import hmac
from datetime import datetime, timezone
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from src.database import connect, record_attempt, REASONS
from src.practice_engine import load_questions, select_questions, submit_answer
from src.scoring import score_attempts
from src.adaptive import adapt
from src.ai_tutor import tutor

load_dotenv()
st.set_page_config(page_title='StudyPilot AI', page_icon='📘', layout='centered')
st.title('📘 StudyPilot AI')
st.caption('Original SAT-style practice, explanations, and transparent progress. Not affiliated with or endorsed by College Board.')
db=connect(os.getenv('DATABASE_PATH','data/progress.sqlite'))

def hash_password(password, salt=None):
    salt=salt or os.urandom(16)
    return salt.hex()+':'+hashlib.pbkdf2_hmac('sha256',password.encode(),salt,250000).hex()

def verify(password, stored):
    salt,digest=stored.split(':')
    return hmac.compare_digest(hash_password(password,bytes.fromhex(salt)).split(':')[1],digest)

if 'user' not in st.session_state:
    with st.form('login'):
        name=st.text_input('Username')
        password=st.text_input('Password',type='password')
        register=st.checkbox('Create a local account')
        go=st.form_submit_button('Continue')
    if go:
        if len(name.strip())<3 or len(password)<8:
            st.error('Use a username of at least 3 characters and a password of at least 8.')
        elif register:
            try:
                cur=db.execute('INSERT INTO users(username,password_hash) VALUES(?,?)',(name.strip(),hash_password(password)))
                db.commit();st.session_state.user=cur.lastrowid;st.rerun()
            except Exception:
                st.error('Username already exists.')
        else:
            row=db.execute('SELECT id,password_hash FROM users WHERE username=?',(name.strip(),)).fetchone()
            if row and verify(password,row[1]):
                st.session_state.user=row[0];st.rerun()
            else: st.error('Invalid username or password.')
    st.stop()

user=st.session_state.user
page=st.sidebar.radio('Navigate',['Home','Practice','Progress','Mistake journal'])
if st.sidebar.button('Log out'):
    for key in list(st.session_state): del st.session_state[key]
    st.rerun()
bank=load_questions(Path(__file__).parent/'data/questions.json')
if page=='Home':
    st.subheader('Practice smarter, one skill at a time')
    st.write('Choose a section, solve original questions, request hints, and track your progress across sessions.')
    st.info('Practice scores are not official SAT scores. AI explanations can be inaccurate; use verified stored explanations as the source of truth.')
    if st.button('Start practice',type='primary'): st.session_state.navigate='Practice';st.rerun()
    if st.session_state.pop('navigate',None)=='Practice': st.info('Select Practice in the sidebar to begin.')
elif page=='Practice':
    if 'questions' not in st.session_state:
        section=st.selectbox('Section',['math','reading-writing'])
        domains=sorted({q.domain for q in bank if q.section==section})
        domain=st.selectbox('Domain',['Any']+domains)
        difficulty=st.selectbox('Difficulty',['Adaptive (start medium)',1,2,3])
        mode=st.radio('Mode',['Practice','Timed simulation (sample bank)'])
        available=[q for q in bank if q.section==section and (domain=='Any' or q.domain==domain)]
        n=st.number_input('Questions',min_value=1,max_value=len(available),value=min(5,len(available)))
        if st.button('Begin',type='primary'):
            try:
                qs=select_questions(available,int(n)) if difficulty=='Adaptive (start medium)' else select_questions(available,int(n),difficulty=difficulty)
                cur=db.execute('INSERT INTO sessions(user_id,started_at,section,mode) VALUES(?,?,?,?)',(user,datetime.now(timezone.utc).isoformat(),section,mode));db.commit()
                st.session_state.update(questions=qs,index=0,attempts=[],session_id=cur.lastrowid,hints=0,started=time.monotonic(),answered=False,adaptive=difficulty=='Adaptive (start medium)',level=2,mode=mode,deadline=time.time()+ (70*60 if section=='math' else 64*60))
                st.rerun()
            except ValueError as e: st.error(str(e))
    else:
        s=st.session_state
        if s.index>=len(s.questions):
            result=score_attempts(s.attempts)
            st.success(f"Session complete: {result['correct']}/{result['total']} correct ({result['percentage']}%)")
            st.write('Skills practiced:',result['skills'])
            st.write('Mistakes:',[a['skill'] for a in s.attempts if not a['correct']])
            if st.button('New session'):
                for key in ['questions','index','attempts','session_id','hints','started','answered','adaptive','level','mode','deadline','selected','hint_text','result']: s.pop(key,None)
                st.rerun()
        else:
            q=s.questions[s.index]
            if s.mode.startswith('Timed'):
                remaining=int(s.deadline-time.time())
                st.write(f'Time remaining: {max(0,remaining)//60}:{max(0,remaining)%60:02}')
                if remaining<=0: st.warning('Time expired. Finish the session to review.');s.index=len(s.questions);st.rerun()
            st.progress(s.index/len(s.questions))
            st.caption(f'Question {s.index+1}/{len(s.questions)} · {q.skill} · difficulty {q.difficulty}')
            st.write('**'+q.prompt+'**')
            if q.image and Path(q.image).is_file(): st.image(q.image)
            if not s.answered:
                selected=st.radio('Choose an answer',list(range(4)),format_func=lambda i:f'{chr(65+i)}. {q.choices[i]}',key=f'choice-{s.index}',index=None)
                if st.button('Get a hint'):
                    s.hints+=1;s.hint_text=tutor(q,action='give_hint',hint_number=min(s.hints,2))
                if s.get('hint_text'): st.info(s.hint_text)
                if st.button('Submit answer',disabled=selected is None,type='primary'):
                    s.selected=selected;s.result=submit_answer(q,selected);s.answered=True;st.rerun()
            else:
                st.success('Correct!' if s.result['correct'] else 'Not quite.')
                st.write('**Verified explanation:**',s.result['explanation'])
                reason=None
                if not s.result['correct']: reason=st.selectbox('Why did you miss it?',REASONS)
                if st.button('Next question / Finish',type='primary'):
                    seconds=round(time.monotonic()-s.started,1)
                    record_attempt(db,s.session_id,user,q,s.selected,s.result['correct'],s.hints,seconds,reason)
                    a={'skill':q.skill,'correct':s.result['correct'],'hints':s.hints,'seconds':seconds}
                    s.attempts.append(a)
                    if s.adaptive:
                        s.level,why,recommend=adapt(s.attempts,s.level,q.skill)
                        s.adaptive_message=f'Current difficulty: {s.level}. {why} Evidence: recent answers in {q.skill}. Next recommendation: {recommend}.'
                        for j in range(s.index+1,len(s.questions)):
                            candidate=next((x for x in bank if x.skill==q.skill and x.difficulty==s.level and x.id not in {y.id for y in s.questions}),None)
                            if candidate: s.questions[j]=candidate
                    s.index+=1;s.answered=False;s.hints=0;s.started=time.monotonic();s.pop('hint_text',None)
                    if s.index==len(s.questions):
                        db.execute('UPDATE sessions SET finished_at=? WHERE id=?',(datetime.now(timezone.utc).isoformat(),s.session_id));db.commit()
                    st.rerun()
            if s.get('adaptive_message'): st.caption(s.adaptive_message)
elif page=='Progress':
    rows=db.execute('SELECT s.section,a.skill,a.correct,a.mistake_reason,s.id FROM attempts a JOIN sessions s ON a.session_id=s.id WHERE s.user_id=? ORDER BY a.id',(user,)).fetchall()
    if not rows: st.info('Complete a practice session to see progress.')
    else:
        import pandas as pd
        df=pd.DataFrame(rows,columns=['section','skill','correct','reason','session'])
        st.subheader('Accuracy by section');st.bar_chart(df.groupby('section').correct.mean()*100)
        st.subheader('Accuracy by skill');st.bar_chart(df.groupby('skill').correct.mean()*100)
        st.subheader('Recent trend');st.line_chart(df.groupby('session').correct.mean()*100)
        reasons=df.reason.dropna()
        st.write('Most common mistake reason:',reasons.mode().iloc[0] if not reasons.empty else 'None yet')
        weakest=df.groupby('skill').correct.mean().idxmin()
        st.info(f'Recommended next practice: {weakest}, based on your lowest observed accuracy.')
elif page=='Mistake journal':
    rows=db.execute('SELECT a.timestamp,a.question_id,a.skill,m.reason,m.notes FROM mistakes m JOIN attempts a ON m.attempt_id=a.id JOIN sessions s ON a.session_id=s.id WHERE s.user_id=? ORDER BY a.id DESC',(user,)).fetchall()
    if rows:
        for timestamp,qid,skill,reason,notes in rows:
            st.write(f'**{qid}** · {skill} · {reason} · {timestamp[:10]}')
    else: st.info('No mistakes recorded yet.')
