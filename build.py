import json
from pathlib import Path
root=Path(__file__).parent
items=[]
base=[('math','algebra','linear-equations','Solve for x: {a}x + {b} = {c}.',lambda a,b,c: (c-b)//a,'Subtract the constant first.','Then divide by the coefficient.'),('math','advanced-math','quadratics','If x² = {c}, what is the positive value of x?',lambda a,b,c:int(c**.5),'Think about square roots.','Find the positive square root.'),('reading-writing','craft-and-structure','vocabulary','In the sentence "The evidence was lucid and easy to follow," lucid most nearly means:',None,'Look at the phrase easy to follow.','Choose a synonym for clear.'),('reading-writing','information-and-ideas','main-idea','A student planted seeds in sun and shade. Those in sun grew taller. What is the main finding?',None,'Compare the two conditions.','Focus on which group grew taller.')]
for section,domain,skill,prompt,solve,h1,h2 in base:
 for i in range(1,13):
  difficulty=(i-1)%3+1
  if skill=='linear-equations':
   a=i%4+2;b=i+1;x=i%6+2;c=a*x+b
   text=prompt.format(a=a,b=b,c=c);choices=[str(x-1),str(x),str(x+1),str(x+2)];idx=1;ex=f'Subtract {b} from both sides, then divide by {a}. x = {x}.'
  elif skill=='quadratics':
   x=i%7+2;text=prompt.format(c=x*x);choices=[str(x-1),str(x+1),str(x),str(-x)];idx=2;ex=f'The positive square root of {x*x} is {x}.'
  elif skill=='vocabulary':
   text=prompt;choices=['unclear','brief','clear','ordinary'];idx=2;ex='The phrase easy to follow supports the meaning clear.'
  else:
   text=prompt;choices=['Shade always improves growth.','The sun-grown seeds grew taller.','Both groups grew equally.','No seeds grew.'];idx=1;ex='The passage directly says seeds grown in sun grew taller.'
  items.append(dict(id=f'{section}-{skill}-{i:03}',section=section,domain=domain,skill=skill,difficulty=difficulty,prompt=text,choices=choices,correct_index=idx,explanation=ex,hint_1=h1,hint_2=h2,source='original'))
(root/'data/questions.json').write_text(json.dumps(items,indent=2))
