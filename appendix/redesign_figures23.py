"""Publication figures using H1's navy, pale-blue, teal and amber palette."""
import statistics

NAVY='#1B365D'
INK='#192D47'
MUTED='#465C76'
EDGE='#C8D4E3'
PALE='#F7F9FC'
TEAL='#1B8A6B'
NF='#8492B4'

def build(SVG, rows, data, timing):
    s=SVG(1080,720,'Paired evaluation and runtime readiness')
    s.text(24,43,'Evaluation results & runtime readiness',30,True,color=NAVY)
    s.rect(26,74,18,12,fill=NF,stroke='none',radius=2)
    s.text(54,86,'No feedback',16,color=MUTED)
    s.rect(208,74,18,12,fill=TEAL,stroke='none',radius=2)
    s.text(236,86,'Feedback-guided',16,color=MUTED)
    s.line(440,80,477,80,color='#D97706',dash=True)
    s.text(488,86,'Rebuilt baseline',16,color=MUTED)
    s.text(1056,86,'5 paired trials',16,anchor='end',color=MUTED)
    for left,maximum,cols,title in [(24,8,(1,2),'a   Public scenarios'),(552,5,(3,4),'b   Hidden scenarios')]:
        s.rect(left,112,504,376,fill=PALE,stroke=EDGE,radius=10)
        s.text(left+22,146,title,22,True,color=NAVY)
        s.text(left+482,146,f'Passed / {maximum}',15,anchor='end',color=MUTED)
        origin=left+72
        step=366/maximum
        for tick in range(maximum+1):
            x=origin+tick*step
            s.line(x,170,x,440,color='#DFE6EF',width=1)
            s.text(x,466,str(tick),15,anchor='middle',color=MUTED)
        for i,row in enumerate(rows):
            y=184+i*52
            s.text(origin-18,y+20,row[0],16,True,anchor='end',color=INK)
            for j,col in enumerate(cols):
                v=row[col]
                if v:s.rect(origin,y+j*18,v*step,13,fill=NF if j==0 else TEAL,stroke='none',radius=0)
                s.text(origin+v*step+8,y+j*18+12,str(v),15,color=INK)
        base=data['baseline']['public_passed' if maximum==8 else 'hidden_passed']
        s.line(origin+base*step,167,origin+base*step,440,color='#D97706',dash=True)
    s.rect(24,510,1032,187,fill='#EBF8F3',stroke='#9CCBBA',radius=10)
    s.text(46,544,'c   Version readiness',22,True,color=NAVY)
    s.text(1034,544,'Median and full range · seconds',16,anchor='end',color=MUTED)
    paths=timing['ab']['paths']
    rb=[a['baseline_ready_ms']/1000 for a in timing['rollback']['attempts']]
    vals=[('In-session activation',paths['A']['readiness_ms_all_successes']['median']/1000,[x/1000 for x in paths['A']['readiness_ms_all_successes']['range']],10),('Cold restart',paths['B']['readiness_ms_all_successes']['median']/1000,[x/1000 for x in paths['B']['readiness_ms_all_successes']['range']],10),('Fault rollback',statistics.median(rb),[min(rb),max(rb)],5)]
    for i,(label,median,ran,n) in enumerate(vals):
        x=46+i*335
        s.rect(x,564,318,111,fill='#FFFFFF',stroke=EDGE,radius=8)
        s.text(x+16,589,label,17,True,color=INK)
        s.text(x+16,628,f'{median:.2f} s',30,True,color=TEAL if i!=1 else NAVY)
        s.text(x+302,626,f'n = {n}',15,anchor='end',color=MUTED)
        s.text(x+16,655,f'Range {ran[0]:.3f}–{ran[1]:.3f} s',15,color=MUTED)
    q2=s.save('figure_2_archived_results')

    s=SVG(1080,650,'Server feedback: submission, processing and response')
    s.text(24,43,'From user report to administrator response',30,True,color=NAVY)
    xs=[260,490,720,950]
    for x,title,sub in zip(xs,['Desktop user','Feedback gateway','Server database','Administrator'],['Confirm the report','Verify cloud identity','Retain the record','Review and respond']):
        s.rect(x-100,73,200,62,fill=PALE,stroke=EDGE,radius=8)
        s.text(x,99,title,18,True,'middle',color=INK)
        s.text(x,121,sub,15,anchor='middle',color=MUTED)
    for top,num,label,fill in [(151,'1','Submit',PALE),(288,'2','Process',PALE),(425,'3','Respond','#EBF8F3')]:
        s.rect(24,top,1032,121,fill=fill,stroke=EDGE,radius=10)
        s.text(46,top+34,num,24,True,color=TEAL if num=='3' else NAVY)
        s.text(46,top+61,label,18,True,color=NAVY)
    for x in xs:s.line(x,138,x,545,color='#C8D4E3',dash=True,width=1)
    def msg(a,b,y,label,color='#526D8A'):
        s.text((xs[a]+xs[b])/2,y-11,label,15,anchor='middle',color=INK)
        s.arrow(xs[a],y,xs[b],y,color=color)
        s.circle(xs[a],y,3,color)
    msg(0,1,198,'Submit confirmed report')
    msg(1,2,252,'Save & issue receipt')
    msg(3,2,335,'Record status & reply')
    msg(2,1,389,'Read saved response')
    msg(1,0,472,'Show reply & status',TEAL)
    msg(3,2,526,'Close the record',TEAL)
    s.rect(24,570,1032,58,fill='#E6F5EF',stroke='#1B8A6B',radius=8)
    s.text(540,605,'2 reports migrated   ·   1 new desktop report   ·   2 administrator changes',19,True,'middle',color=NAVY)
    return [q2,s.save('figure_3_server_feedback_sequence')]
