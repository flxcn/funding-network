"""Project-level breakdown of the two Schmidt Sciences cohorts in the audit."""
BASE = 'https://www.schmidtsciences.org/'
SAFETY = BASE + 'new-10-million-ai-safety-science-program-launched-for-foundational-research/'
WORK = BASE + 'schmidt-sciences-awards-over-3-million-to-study-ais-impact-on-jobs/'
ROSTER = 'https://aisafety.fund/schmidt-sciences/science-of-trustworthy-ai'
OHIO = 'https://staging.tdai.osu.edu/news/event-recap-schmidt-sciences-coefficient-giving-opportunities-ai-focused-faculty-research'
ILLINOIS = 'https://siebelschool.illinois.edu/news/schmidt-sciences-AI-safety'
SAFETY_ROWS = [
('Huan Sun, Yu Su & Zhiqiang Lin','Ohio State University','Testing computer-use agents in adversarial web environments'),
('Sanjeev Arora','Princeton University','Compositional generalization tests for AI safety'),
('Florian Tramèr','ETH Zurich','Formal defenses against prompt injection'),
('Zhijing Jin & Mrinmaya Sachan','University of Toronto','Using interpretability to detect benchmark contamination'),
('Evan Miyazono & Alexandre Rademaker','','Formal verification of software'),
('Ziang Xiao','Johns Hopkins University','BenchCraft: measurement theory for benchmark design'),
('Diyi Yang','Stanford University','Privacy risks in multi-agent systems'),
('Mykel Kochenderfer','Stanford University','Adaptive stress testing and failure classification'),
('Daniel Kang','University of Illinois Urbana-Champaign','Agent and cybersecurity benchmarks'),
('Aditi Raghunathan','Carnegie Mellon University','Dynamic games for multi-agent safety'),
('Yarin Gal','University of Oxford','Tracking harmful capabilities across model generations'),
('Anna Leshinskaya','University of California, Irvine','Cognitive alignment and moral decisions'),
('Bo Li','University of Illinois Urbana-Champaign','Multi-agent environments for testing and evaluation'),
('Shlomo Zilberstein','University of Massachusetts Amherst','Dynamic trust in multi-agent systems'),
('Zico Kolter','Carnegie Mellon University','Why adversarial attacks transfer across models'),
('Karthik Narasimhan','Princeton University','Robustness and control of software engineering agents'),
('David Krueger','','How generalization can confound contamination tests'),
('Dawn Song','University of California, Berkeley','Safety in evolving multi-agent systems'),
('Nicolas Flammarion','EPFL','Robust model-based scoring of agent alignment'),
('Maarten Sap','Carnegie Mellon University','OpenAgentSafety: harms in agent interactions'),
('Adam Gleave','','Eliciting and testing deception and misinformation'),
('Sharon Li','University of Wisconsin–Madison','Conformal safety assurance for language models'),
('Yoshua Bengio','','Guardrails for frontier models and Scientist AI'),
('Arvind Narayanan','Princeton University','Improving reliability of AI agents'),
('Tatsunori Hashimoto','Stanford University','Meta-analysis of language model capabilities'),
('Sanmi Koyejo','Stanford University','Scaling laws for interventions and model safety'),
('Lead not confirmed','','Long-term safety behavior of agents'),
]
WORK_ROWS = [
('Youn Baek','New York University','AI and the concentration of knowledge workers'),
('Johanna Barop','University of Oxford','Worker participation in decisions about AI adoption'),
('Daniel Björkegren','Columbia University','AI training for health workers in underserved areas'),
('Silvia Castro','INSEAD','Generative AI in East African banks'),
('Richard Freund','','AI-assisted recruiting for Kenyan small businesses'),
('Paul Gertler','University of California, Berkeley','AI and public procurement in Chile'),
('Luca Henkel','Erasmus University Rotterdam','How personalization affects worker adoption of AI'),
('Mitchell Hoffman','University of California, Santa Barbara','AI, disability and earnings among delivery workers'),
('Ben Hyman','University of California, Los Angeles','Helping workers retrain for AI through existing programs'),
('Brian Jabarian','University of Chicago','How AI changes work and decisions in business processes'),
('Hyunjin Kim','INSEAD','AI adoption by Southeast Asian small businesses'),
('Tim Köhler','University of Cape Town','AI career guidance for unemployed youth in South Africa'),
('Johanna Barop & Joseph Levine','University of Oxford','Access to AI by text message in Sierra Leone'),
('Benjamin Manning','Massachusetts Institute of Technology','AI agents and job matching on Upwork'),
('Kristina McElheran','University of Toronto','AI adoption, wages and career trajectories in the US'),
('Jiarui (Jerry) Qian','University of Virginia','How AI automation changes scientists’ work'),
('Simon Quach','University of Southern California','How rideshare drivers respond to autonomous taxis'),
('Jorge Tamayo','Harvard University','Industrial copilots, productivity and worker autonomy'),
('Nety Wu','INSEAD','AI and experimentation in consumer goods R&D'),
]
assert len(SAFETY_ROWS)==27 and len(WORK_ROWS)==19

def insert(add):
    for program, rows, year, date, domain, release in [
        ('AI Safety Science',SAFETY_ROWS,2025,'2025-02-11','Technical',SAFETY),
        ('AI at Work',WORK_ROWS,2026,'2026-01-27','Sociotechnical',WORK),
    ]:
        for lead, institution, title in rows:
            source = release
            amount = None
            note = 'The announcement names the project lead; the legal payee and exact award amount are not specified. The date is the cohort announcement.'
            if rows is SAFETY_ROWS:
                source = {'Daniel Kang':ILLINOIS,'Bo Li':ILLINOIS,
                          'Zhijing Jin & Mrinmaya Sachan':BASE+'grantee/zhijing-jin/',
                          'David Krueger':BASE+'grantee/david-krueger/',
                          'Anna Leshinskaya':'https://scholarconnect.uci.edu/aleshins',
                          'Ziang Xiao':'https://www.cs.jhu.edu/news/ziang-xiao-joins-schmidt-sciences-ai-safety-science-program/',
                          'Lead not confirmed':'https://openreview.net/pdf?id=p2DJSOR4bf'}.get(lead,ROSTER)
                note = 'Project and lead identified from the cohort roster or recipient reporting. The date is the cohort announcement. Individual award amount and legal payee are not verified.'
                note += {'Zhijing Jin & Mrinmaya Sachan':' Toronto is the institution listed for Jin by Schmidt Sciences.',
                         'David Krueger':' Schmidt Sciences lists Mila as the institution; university affiliations are not treated as the project host.',
                         'Yoshua Bengio':' Schmidt Sciences identifies Mila as the research affiliation.'}.get(lead,'')
                if source == ROSTER:
                    note += ' The linked roster includes estimates; those are not used here.'
                if lead == 'Lead not confirmed':
                    note = 'A paper acknowledges support for this project; the grant lead and award amount are not confirmed.'
                if institution == 'Ohio State University':
                    source, amount = OHIO, 500000
                    note = 'Ohio State reports one $500,000 grant to the three researchers for this project. It is part of the cohort total.'
            else:
                note += ' The cohort’s $200,000 per-study ceiling is not an individual award amount.'
                note += {'Silvia Castro':' Also affiliated with LMU Munich.',
                         'Tim Köhler':' Also affiliated with Stellenbosch University.',
                         'Richard Freund':' Listed affiliations: MIDE Development and UNU-WIDER.'}.get(lead,'')
            add('Philanthropy',['Schmidt Sciences'], lead if lead!='Lead not confirmed' else title,title,
                'Project announced',classification='Cohort project',domain=domain,date=date,fy=year,
                annual={},amount=amount,currency='USD' if amount else '',counted=False,context=False,
                note=note,source=source,qualifier=program,program=program,institution=institution,
                cohort_source=release)
