import pytest
from src.models import Question
from src.practice_engine import select_questions,submit_answer
from src.scoring import score_attempts
from src.adaptive import adapt
Q=Question('x','math','algebra','linear',2,'2x=4',['1','2','3','4'],1,'Divide by 2','Divide','Try 4/2')
def test_empty():
    with pytest.raises(ValueError): select_questions([],1)
def test_too_many():
    with pytest.raises(ValueError): select_questions([Q],2)
def test_unique():
    assert len(select_questions([Q,Q],1))==1
    with pytest.raises(ValueError): select_questions([Q,Q],2)
def test_answers():
    assert submit_answer(Q,1)['correct']
    assert not submit_answer(Q,0)['correct']
def test_score():
    assert score_attempts([{'skill':'linear','correct':True},{'skill':'linear','correct':False}])['percentage']==50
def test_adaptive_up_and_cap():
    h=[{'skill':'linear','correct':True,'hints':0}]*2
    assert adapt(h,2,'linear')[0]==3
    assert adapt(h,3,'linear')[0]==3
def test_adaptive_down_and_floor():
    h=[{'skill':'linear','correct':False}]*2
    assert adapt(h,2,'linear')[0]==1
    assert adapt(h,1,'linear')[0]==1
def test_adaptive_related():
    assert adapt([{'skill':'linear','correct':True,'hints':0}]*3,2,'linear')[2]=='related skill'
def test_adaptive_no_change():
    assert adapt([],2,'linear')[0]==2
    assert adapt([{'skill':'linear','correct':True,'hints':2}]*2,2,'linear')[0]==2
