"""Fixed fictional peer experiences. Each speaker describes one past offering only."""
TOPICS = {
    'workload': 'difficulty, workload and independent help needed',
    'assessment': 'assessment format, marking and expected grades',
    'teaching': 'teaching style, feedback and access to explanations',
    'fit': 'interest, practical skills and career fit',
    'timing': 'when the work falls and how it fits other commitments',
}

# The same archived accounts are available regardless of who asks or which course they favour.
ACCOUNTS = {
    'C01': {
        'workload': 'My data project took about four hours in a normal week. Cleaning the dataset took me two full evenings near the end; choosing a smaller dataset would have helped.',
        'assessment': 'I chose the individual project. I could see a marked example and the rubric before choosing my topic. I kept a methods log and could explain how my own mark was earned. The short presentation cost me some marks.',
        'teaching': 'At each milestone I brought a draft chart. The tutor marked one concrete issue in it and I could fix that before the next milestone. I got less help when I arrived with only a broad question.',
        'fit': 'I built a small reproducible analysis from real data and later showed the project in an internship interview. I spent more time explaining trade-offs to a nontechnical audience than writing software.',
        'timing': 'As an individual student I scheduled my project work myself. I finished most of it in daytime gaps, though the final report and presentation took the same busy week.',
    },
    'C02': {
        'workload': 'I expected the three individual exercises to be light. Debugging the second and third took me twelve to fourteen hours a week for several weeks. I finished independently, but even with prior coding experience I often spent two evenings stuck on one failure.',
        'assessment': 'I liked being graded individually. My designs worked in the demonstrations but I lost marks on cases I had not anticipated. My marks on the last two exercises were 58 and 62; the written comments explained the deductions afterwards.',
        'teaching': 'I received written comments on all three exercises. Twice they reached me after I had already handed in the next exercise. The worked examples made sense in class, but I could not get feedback on my own design in time to revise it.',
        'fit': 'I practised documenting design patterns from a supplied specification. That was good practice for architecture, but I left without a working project or user study to show at my product-development interview.',
        'timing': 'The three deadlines were staggered. On the last two, fixing issues from my own tests spilled into four consecutive evenings before each hand-in. I could choose the hours, but I could not move those peaks away from other assignments.',
    },
    'C03': {
        'workload': 'The weekly labs let me check one step at a time and get unstuck in the room. I normally finished with two to four hours of private review. Studying for the written exam took a concentrated week at the end.',
        'assessment': 'The lab checks showed me which methods I had mastered. Worked practice questions closely matched the style of my individual written exam, so I could practise to a clear standard. The time limit still mattered.',
        'teaching': 'I tried a small example in the lab and got an explanation while my code was on screen. I used that feedback in the next lab. The readings felt abstract if I skipped the practical session.',
        'fit': 'I wrote and debugged a small model in the labs and later reused the evaluation script in a software internship. The theory readings were less useful to me than that hands-on implementation.',
        'timing': 'Most of my lab work was finished in the scheduled session. I reserved a short daytime review afterwards and rarely worked evenings until the final exam week.',
    },
    'C04': {
        'workload': 'I chose one tightly scoped case and usually spent three or four hours a week on the report. Changing the research question late would have made that much harder. I rehearsed the presentation alone.',
        'assessment': 'For my individual case report I could compare my evidence against a sample report and marking comments. The oral presentation was short but its follow-up questions were harder to predict.',
        'teaching': 'My tutor walked me through a sample case and explained why particular claims were weak. My own report feedback arrived at the end, so I would not count on an early personal draft review.',
        'fit': 'I ran a usability study, converted observations into design changes, and used the finished case in a product-design interview. I wrote very little code, which disappointed a friend who wanted more programming.',
        'timing': 'I arranged my individual case work in short sessions around other classes. The report and oral presentation were close together near term end, so I started rehearsal early.',
    },
}
