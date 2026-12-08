import os

from sqlalchemy import text

from config import db, app
from entities.reference import Reference
from repositories.reference_repository import add_reference

DEMO_REFERENCES =   [ Reference("book", "knuth2009art", {
        "author": "Knuth, Donald E.",
        "title": "The Art of Computer Programming: Fascicles 0-4",
        "volume": "4",
        "edition": "1st",
        "publisher": "Addison-Wesley Professional",
        "address": "Upper Saddle River, NJ",
        "year": "2009",
        "isbn": "0321637135",
    }, tags=["algorithms", "classic"]),
    Reference("book", "kopka1993guide", {
        "author": "Kopka, Helmut and Daly, Patrick W.",
        "title": "A Guide to LaTeX: Document Preparation for Beginners and Advanced Users",
        "publisher": "Addison-Wesley",
        "address": "Wokingham, England",
        "year": "1993",
    }, tags=["LaTeX"]),
    Reference("book", "spector2008data", {
        "author": "Spector, Phil",
        "title": "Data Manipulation with R",
        "publisher": "Springer",
        "address": "New York",
        "year": "2008",
        "doi": "10.1007/978-0-387-74731-6",
    }, tags=["R", "statistics"]),
    Reference("book", "boyd2004convex", {
        "author": "Boyd, Stephen and Vandenberghe, Lieven",
        "title": "Convex Optimization",
        "publisher": "Cambridge University Press",
        "address": "Cambridge",
        "year": "2004",
    }, tags=["optimization"]),
    Reference("book", "rawlings2017model", {
        "author": "Rawlings, James B. and Mayne, David Q. and Diehl, Moritz M.",
        "title": "Model Predictive Control: Theory, Computation, and Design",
        "edition": "2nd",
        "publisher": "Nob Hill Publishing",
        "address": "Madison, WI",
        "year": "2017",
    }, tags=["control theory", "optimization"]),
    Reference("book", "clements2010documenting", {
        "author": "Clements, Paul and Bachmann, Felix and Bass, Len and Garlan, David "
                  "and Ivers, James and Little, Reed and Merson, Paulo and Nord, Robert "
                  "and Stafford, Judith",
        "title": "Documenting Software Architectures: Views and Beyond",
        "edition": "2nd",
        "publisher": "Addison-Wesley",
        "address": "Boston, MA",
        "year": "2010",
    }, tags=["documentation", "software architecture"]),
    Reference("book", "breazeal2002designing", {
        "author": "Breazeal, Cynthia L.",
        "title": "Designing Sociable Robots",
        "publisher": "MIT Press",
        "address": "Cambridge, MA",
        "year": "2002",
    }, tags=["HCI", "robotics"]),
    Reference("book", "thrun2005probabilistic", {
        "author": "Thrun, Sebastian and Burgard, Wolfram and Fox, Dieter",
        "title": "Probabilistic Robotics",
        "publisher": "MIT Press",
        "address": "Cambridge, MA",
        "year": "2005",
    }, tags=["probability", "robotics", "to read"]),
    Reference("book", "kruchten2019managing", {
        "author": "Kruchten, Philippe and Nord, Robert L. and Ozkaya, Ipek",
        "title": "Managing Technical Debt: Reducing Friction in Software Development",
        "publisher": "Addison-Wesley",
        "address": "Boston, MA",
        "year": "2019",
    }, tags=["software architecture", "technical debt", "to read"]),
    Reference("book", "reiss2023new", {
        "author": "Reiss, Michael J. and Ruse, Michael",
        "title": "The New Biology: A Battle between Mechanism and Organicism",
        "publisher": "Harvard University Press",
        "address": "Cambridge, MA",
        "year": "2023",
    }, tags=["biology"]),

    # ========== Journal articles ==========
    Reference("article", "ng2012can", {
        "author": "Ng, Wan",
        "title": "Can We Teach Digital Natives Digital Literacy?",
        "journal": "Computers & Education",
        "volume": "59",
        "number": "3",
        "pages": "1065--1078",
        "year": "2012",
        "doi": "10.1016/j.compedu.2012.04.016",
    }, tags=["digital literacy", "education"]),
    Reference("article", "okeeffe2011impact", {
        "author": "O'Keeffe, Gwenn Schurgin and Clarke-Pearson, Kathleen",
        "title": "The Impact of Social Media on Children, Adolescents, and Families",
        "journal": "Pediatrics",
        "volume": "127",
        "number": "4",
        "pages": "800--804",
        "year": "2011",
        "doi": "10.1542/peds.2011-0054",
    }, tags=["social media"]),
    Reference("article", "pedaste2023digital", {
        "author": "Pedaste, Margus and Kallas, Katrin and Baucal, Aleksandar",
        "title": "Digital Competence Test for Learning in Schools: Development of Items and Scales",
        "journal": "Computers & Education",
        "volume": "203",
        "pages": "104830",
        "year": "2023",
        "doi": "10.1016/j.compedu.2023.104830",
    }, tags=["digital literacy", "education"]),
    Reference("article", "scherer2016taking", {
        "author": "Scherer, Ronny",
        "title": "Taking a Future Perspective by Learning from the Past -- A Systematic "
                 "Review of Assessment Instruments That Aim to Measure Primary and "
                 "Secondary School Students' ICT Literacy",
        "journal": "Educational Research Review",
        "volume": "19",
        "pages": "58--84",
        "year": "2016",
        "doi": "10.1016/j.edurev.2016.05.002",
    }, tags=["digital literacy", "education", "survey"]),
    Reference("article", "brooks1986robust", {
        "author": "Brooks, Rodney A.",
        "title": "A Robust Layered Control System for a Mobile Robot",
        "journal": "IEEE Journal on Robotics and Automation",
        "volume": "2",
        "number": "1",
        "pages": "14--23",
        "year": "1986",
        "doi": "10.1109/JRA.1986.1087032",
    }, tags=["classic", "robotics"]),
    Reference("article", "bristow2006survey", {
        "author": "Bristow, Douglas A. and Tharayil, Marina and Alleyne, Andrew G.",
        "title": "A Survey of Iterative Learning Control",
        "journal": "IEEE Control Systems Magazine",
        "volume": "26",
        "number": "3",
        "pages": "96--114",
        "year": "2006",
        "doi": "10.1109/MCS.2006.1636313",
    }, tags=["control theory", "survey"]),
    Reference("article", "olfati2004consensus", {
        "author": "Olfati-Saber, Reza and Murray, Richard M.",
        "title": "Consensus Problems in Networks of Agents with Switching Topology and Time-Delays",
        "journal": "IEEE Transactions on Automatic Control",
        "volume": "49",
        "number": "9",
        "pages": "1520--1533",
        "year": "2004",
        "doi": "10.1109/TAC.2004.834113",
    }, tags=["control theory", "multi-agent systems"]),
    Reference("article", "brambilla2013swarm", {
        "author": "Brambilla, Manuele and Ferrante, Eliseo and Birattari, Mauro and Dorigo, Marco",
        "title": "Swarm Robotics: A Review from the Swarm Engineering Perspective",
        "journal": "Swarm Intelligence",
        "volume": "7",
        "number": "1",
        "pages": "1--41",
        "year": "2013",
        "doi": "10.1007/s11721-012-0075-2",
    }, tags=["robotics", "survey", "swarm robotics"]),
    Reference("article", "cloutier2010concept", {
        "author": "Cloutier, Robert and Muller, Gerrit and Verma, Dinesh and Nilchiani, "
                  "Roshanak and Hole, Eirik and Bone, Mary",
        "title": "The Concept of Reference Architectures",
        "journal": "Systems Engineering",
        "volume": "13",
        "number": "1",
        "pages": "14--27",
        "year": "2010",
        "doi": "10.1002/sys.20129",
    }, tags=["reference architecture", "software architecture"]),
    Reference("article", "poorter2012biomass", {
        "author": "Poorter, Hendrik and Niklas, Karl J. and Reich, Peter B. and Oleksyn, "
                  "Jacek and Poot, Pieter and Mommer, Liesje",
        "title": "Biomass Allocation to Leaves, Stems and Roots: Meta-Analyses of "
                 "Interspecific Variation and Environment Control",
        "journal": "New Phytologist",
        "volume": "193",
        "number": "1",
        "pages": "30--50",
        "year": "2012",
        "doi": "10.1111/j.1469-8137.2011.03952.x",
    }, tags=["biology"]),

    # ========== Theses ==========
    Reference("phdthesis", "clarkson1985algorithms", {
        "author": "Clarkson, Kenneth Lee",
        "title": "Algorithms for Closest-Point Problems (Computational Geometry)",
        "school": "Stanford University",
        "address": "Stanford, CA",
        "year": "1985",
        "note": "AAT 8506171",
    }, tags=["algorithms", "computational geometry"]),
    Reference("phdthesis", "spector1983analysis", {
        "author": "Spector, Phil",
        "title": "Analysis of Long Time Series",
        "school": "Texas A&M University",
        "address": "College Station, TX",
        "year": "1983",
    }, tags=["statistics"]),
    Reference("mastersthesis", "gundaliya2000optimal", {
        "author": "Gundaliya, P. J.",
        "title": "Optimal Design of Bus Transit Network Using Genetic Algorithm",
        "school": "Indian Institute of Technology",
        "address": "Bombay, India",
        "year": "2000",
        "type": "M.Tech. Dissertation",
    }, tags=["genetic algorithms", "optimization"]),
    Reference("mastersthesis", "carvalho2002epidemiologia", {
        "author": "Madeira de Carvalho, Luis Manuel",
        "title": "Epidemiologia e Controlo da Estrongilidose em Diferentes Sistemas "
                 "de Produção Equina em Portugal",
        "school": "Faculdade de Medicina Veterinária",
        "address": "Lisbon, Portugal",
        "year": "2002",
    }),
    Reference("phdthesis", "pieper1969kinematics", {
        "author": "Pieper, Donald L.",
        "title": "The Kinematics of Manipulators under Computer Control",
        "school": "Stanford University",
        "address": "Stanford, CA",
        "year": "1969",
    }, tags=["classic", "robotics"]),
    Reference("phdthesis", "brost1991analysis", {
        "author": "Brost, Randy C.",
        "title": "Analysis and Planning of Planar Robotic Manipulation Tasks",
        "school": "Carnegie Mellon University",
        "address": "Pittsburgh, PA",
        "year": "1991",
    }, tags=["robotics"]),
    Reference("mastersthesis", "lee2020design", {
        "author": "Lee, Minho",
        "title": "Design and Implementation of a Low-Cost IoT Sensor Node for Smart Agriculture",
        "school": "Seoul National University",
        "address": "Seoul, South Korea",
        "year": "2020",
        "type": "Master's thesis",
    }, tags=["IoT"]),
    Reference("phdthesis", "zhang2018deep", {
        "author": "Zhang, Wei",
        "title": "Deep Reinforcement Learning for Autonomous Navigation in Unknown Environments",
        "school": "Tsinghua University",
        "address": "Beijing, China",
        "year": "2018",
    }, tags=["machine learning", "robotics", "to read"]),

    # ========== Conference papers ==========
    Reference("inproceedings", "andler1979predicate", {
        "author": "Andler, Sten",
        "title": "Predicate Path Expressions",
        "booktitle": "Proceedings of the 6th ACM SIGACT-SIGPLAN Symposium on "
                     "Principles of Programming Languages",
        "series": "POPL '79",
        "pages": "226--236",
        "year": "1979",
        "address": "San Antonio, TX",
        "publisher": "ACM",
        "doi": "10.1145/567752.567774",
    }, tags=["programming languages"]),
    Reference("inproceedings", "rodriguez2016development", {
        "author": "Rodriguez-de-Dios, Isabel and Igartua, Juan-José and "
                  "González-Vázquez, Alejandro",
        "title": "Development and Validation of a Digital Literacy Scale for Teenagers",
        "booktitle": "Proceedings of the Fourth International Conference on "
                     "Technological Ecosystems for Enhancing Multiculturality",
        "pages": "1067--1072",
        "year": "2016",
        "publisher": "ACM",
        "address": "New York",
        "doi": "10.1145/3012430.3012648",
    }, tags=["digital literacy"]),
    Reference("inproceedings", "stanoevska2017modeling", {
        "author": "Stanoevska-Slabeva, Katarina and others",
        "title": "Modeling and Measuring Social Media Literacy of Digital Natives "
                 "in the Example of the Lake Constance Region",
        "booktitle": 
        "Proceedings of the International Conference on Information Systems (ICIS 2017)",
        "year": "2017",
        "address": "Seoul, South Korea",
    }, tags=["digital literacy", "social media"]),
    Reference("inproceedings", "oller1991predictive", {
        "author": "Ollero, Anibal and Amidi, Omead",
        "title":
        "Predictive Path Tracking of Mobile Robots: Application to the CMU Navlab",
        "booktitle": 
        "Proceedings of the Fifth International Conference on Advanced Robotics (ICAR '91)",
        "pages": "1081--1086",
        "year": "1991",
        "address": "Pisa, Italy",
    }, tags=["control theory", "robotics"]),
    Reference("inproceedings", "pratt1995series", {
        "author": "Pratt, Gill A. and Williamson, Matthew M.",
        "title": "Series Elastic Actuators",
        "booktitle": "Proceedings of the IEEE/RSJ International Conference on "
                     "Intelligent Robots and Systems",
        "pages": "399--406",
        "year": "1995",
        "address": "Pittsburgh, PA",
        "publisher": "IEEE",
    }, tags=["robotics"]),
    Reference("inproceedings", "riener2005patient", {
        "author": "Riener, Robert and Lünenburger, Lars and Jezernik, Saso and "
                  "Anderschitz, Martin and Colombo, Gery and Dietz, Volker",
        "title": "Patient-Cooperative Strategies for Robot-Aided Treadmill Training: "
                 "First Experimental Results",
        "booktitle": "IEEE Transactions on Neural Systems and Rehabilitation Engineering",
        "volume": "13",
        "number": "3",
        "pages": "380--394",
        "year": "2005",
    }, tags=["rehabilitation", "robotics"]),
    Reference("inproceedings", "rubenstein2014programmable", {
        "author": "Rubenstein, Michael and Cornejo, Alejandro and Nagpal, Radhika",
        "title": "Programmable Self-Assembly in a Thousand-Robot Swarm",
        "booktitle": "Science",
        "volume": "345",
        "number": "6198",
        "pages": "795--799",
        "year": "2014",
    }, tags=["robotics", "swarm robotics"]),
    Reference("inproceedings", "damaceno2022towards", {
        "author": "Damaceno, K. and Nakagawa, E. Y. and Braga, R.",
        "title": "Towards an Understanding of Technical Debt in Reference Architectures",
        "booktitle": "Proceedings of the Brazilian Symposium on Software Quality",
        "pages": "257--262",
        "year": "2022",
        "doi": "10.1145/3555228.3555270",
    }, tags=["reference architecture", "technical debt"]),
    Reference("inproceedings", "galster2011empirically", {
        "author": "Galster, Matthias and Avgeriou, Paris",
        "title": "Empirically-Grounded Reference Architectures: A Proposal",
        "booktitle": "Proceedings of the Joint ACM SIGSOFT Conference on Quality of "
                     "Software Architectures and ACM SIGSOFT Symposium on Architecting "
                     "Critical Systems (QoSA-ISARCS '11)",
        "pages": "153--158",
        "year": "2011",
        "publisher": "ACM",
        "doi": "10.1145/2000259.2000285",
    }, tags=["reference architecture", "software architecture"]),
    Reference("inproceedings", "doane1990expertise", {
        "author": "Doane, Stephanie M. and Pellegrino, James W. and Klatzky, Roberta L.",
        "title": "Expertise in a Computer Operating System: Conceptualization and Performance",
        "booktitle": "Human--Computer Interaction",
        "volume": "5",
        "number": "2",
        "pages": "267--304",
        "year": "1990",
    }, tags=["HCI"]),

    # ========== Technical reports ==========
    Reference("techreport", "harel1978logics", {
        "author": "Harel, David",
        "title": "Logics of Programs: Axiomatics and Descriptive Power",
        "institution": "Massachusetts Institute of Technology, Laboratory for Computer Science",
        "address": "Cambridge, MA",
        "year": "1978",
        "number": "MIT/LCS/TR-200",
    }),
    Reference("techreport", "kazman2000atam", {
        "author": "Kazman, Rick and Klein, Mark and Clements, Paul",
        "title": "ATAM: Method for Architecture Evaluation",
        "institution": "Software Engineering Institute, Carnegie Mellon University",
        "address": "Pittsburgh, PA",
        "year": "2000",
        "number": "CMU/SEI-2000-TR-004",
    }, tags=["software architecture"]),
    Reference("techreport", "lobovikov2007world", {
        "author": 
        "Lobovikov, Maxim and Paudel, Shyam and Piazza, Marco and Ren, Hong and Wu, Junqi",
        "title": "World Bamboo Resources: A Thematic Study Prepared in the Framework "
                 "of the Global Forest Resources Assessment 2005",
        "institution": "Food and Agriculture Organization of the United Nations",
        "address": "Rome",
        "year": "2007",
        "type": "Non-Wood Forest Products Working Document",
        "number": "18",
    }, tags=["bamboo"]),
    Reference("techreport", "lugt2009bamboo", {
        "author": "van der Lugt, Pablo and Vogtländer, Joost and Brezet, Han",
        "title": "Bamboo: A Sustainable Solution for Western Europe Design Cases, "
                 "LCAs and Land Use",
        "institution": "International Network for Bamboo and Rattan (INBAR)",
        "address": "Beijing, China",
        "year": "2009",
        "type": "Technical Report",
    }, tags=["bamboo", "sustainability"]),
    Reference("techreport", "oecd2023shaping", {
        "author": "OECD",
        "title": "Shaping Digital Education: Enabling Factors for Quality, Equity and Efficiency",
        "institution": "OECD Publishing",
        "address": "Paris",
        "year": "2023",
        "doi": "10.1787/bac4dc9f-en",
    }, tags=["education"]),
    Reference("techreport", "reder2017european", {
        "author": "Reder, Christine",
        "title": "European Framework for the Digital Competence of Educators: DigCompEdu",
        "institution": "Publications Office of the European Union",
        "address": "Luxembourg",
        "year": "2017",
        "series": "EUR -- Scientific and Technical Research Series",
        "volume": "28775",
    }, tags=["digital literacy", "education"]),
    Reference("techreport", "ictliteracy2002digital", {
        "author": "International ICT Literacy Panel",
        "title": "Digital Transformation: A Framework for ICT Literacy",
        "institution": "Educational Testing Service",
        "address": "Princeton, NJ",
        "year": "2002",
    }, tags=["digital literacy"]),
    Reference("techreport", "paudyal2022ecosystem", {
        "author": "Paudyal, Kiran and Yanxia, Li and Long, Trinh Thang and Adhikari, "
                  "Shyam and Lama, Sudarshan and Bhatta, Kishor Prasad",
        "title": "Ecosystem Services from Bamboo Forests: Key Findings, Lessons Learnt "
                 "and Call for Actions from Global Synthesis",
        "institution": "International Network for Bamboo and Rattan (INBAR)",
        "address": "Beijing, China",
        "year": "2022",
    }, tags=["bamboo", "sustainability"]),
    Reference("techreport", "naithani2010genetic", {
        "author": "Naithani, S. and Pande, P. K.",
        "title": "Genetic Improvement and Conservation of Genetic Resources of Some "
                 "Economically Important Bamboo Species of North-Eastern India",
        "institution": "Forest Research Institute",
        "address": "Dehradun, India",
        "year": "2010",
        "type": "Report",
    }),
    Reference("techreport", "iso2019architecture", {
        "author": "ISO/IEC/IEEE",
        "title": "ISO/IEC/IEEE 42030:2019 -- Software, Systems and Enterprise -- "
                 "Architecture Evaluation Framework",
        "institution": "International Organization for Standardization",
        "address": "Geneva, Switzerland",
        "year": "2019",
    }, tags=["software architecture", "standard"]),
]

LARGE_TEST_REFERENCES = [    Reference("book", "knuth2009art", {
        "author": "Knuth, Donald E.",
        "title": "The Art of Computer Programming: Fascicles 0-4",
        "volume": "4",
        "edition": "1st",
        "publisher": "Addison-Wesley Professional",
        "address": "Upper Saddle River, NJ",
        "year": "2009",
        "isbn": "0321637135",
    }),
    Reference("book", "kopka1993guide", {
        "author": "Kopka, Helmut and Daly, Patrick W.",
        "title": "A Guide to LaTeX: Document Preparation for Beginners and Advanced Users",
        "publisher": "Addison-Wesley",
        "address": "Wokingham, England",
        "year": "1993",
    }),
    Reference("book", "spector2008data", {
        "author": "Spector, Phil",
        "title": "Data Manipulation with R",
        "publisher": "Springer",
        "address": "New York",
        "year": "2008",
        "doi": "10.1007/978-0-387-74731-6",
    }),
    Reference("book", "boyd2004convex", {
        "author": "Boyd, Stephen and Vandenberghe, Lieven",
        "title": "Convex Optimization",
        "publisher": "Cambridge University Press",
        "address": "Cambridge",
        "year": "2004",
    }),
    Reference("book", "rawlings2017model", {
        "author": "Rawlings, James B. and Mayne, David Q. and Diehl, Moritz M.",
        "title": "Model Predictive Control: Theory, Computation, and Design",
        "edition": "2nd",
        "publisher": "Nob Hill Publishing",
        "address": "Madison, WI",
        "year": "2017",
    }),
    Reference("book", "clements2010documenting", {
        "author": "Clements, Paul and Bachmann, Felix and Bass, Len and Garlan, David "
                  "and Ivers, James and Little, Reed and Merson, Paulo and Nord, Robert "
                  "and Stafford, Judith",
        "title": "Documenting Software Architectures: Views and Beyond",
        "edition": "2nd",
        "publisher": "Addison-Wesley",
        "address": "Boston, MA",
        "year": "2010",
    }),
    Reference("book", "breazeal2002designing", {
        "author": "Breazeal, Cynthia L.",
        "title": "Designing Sociable Robots",
        "publisher": "MIT Press",
        "address": "Cambridge, MA",
        "year": "2002",
    }),
    Reference("book", "thrun2005probabilistic", {
        "author": "Thrun, Sebastian and Burgard, Wolfram and Fox, Dieter",
        "title": "Probabilistic Robotics",
        "publisher": "MIT Press",
        "address": "Cambridge, MA",
        "year": "2005",
    }),
    Reference("book", "kruchten2019managing", {
        "author": "Kruchten, Philippe and Nord, Robert L. and Ozkaya, Ipek",
        "title": "Managing Technical Debt: Reducing Friction in Software Development",
        "publisher": "Addison-Wesley",
        "address": "Boston, MA",
        "year": "2019",
    }),
    Reference("book", "reiss2023new", {
        "author": "Reiss, Michael J. and Ruse, Michael",
        "title": "The New Biology: A Battle between Mechanism and Organicism",
        "publisher": "Harvard University Press",
        "address": "Cambridge, MA",
        "year": "2023",
    }),

    # ========== Journal articles ==========
    Reference("article", "ng2012can", {
        "author": "Ng, Wan",
        "title": "Can We Teach Digital Natives Digital Literacy?",
        "journal": "Computers & Education",
        "volume": "59",
        "number": "3",
        "pages": "1065--1078",
        "year": "2012",
        "doi": "10.1016/j.compedu.2012.04.016",
    }),
    Reference("article", "okeeffe2011impact", {
        "author": "O'Keeffe, Gwenn Schurgin and Clarke-Pearson, Kathleen",
        "title": "The Impact of Social Media on Children, Adolescents, and Families",
        "journal": "Pediatrics",
        "volume": "127",
        "number": "4",
        "pages": "800--804",
        "year": "2011",
        "doi": "10.1542/peds.2011-0054",
    }),
    Reference("article", "pedaste2023digital", {
        "author": "Pedaste, Margus and Kallas, Katrin and Baucal, Aleksandar",
        "title": "Digital Competence Test for Learning in Schools: Development of Items and Scales",
        "journal": "Computers & Education",
        "volume": "203",
        "pages": "104830",
        "year": "2023",
        "doi": "10.1016/j.compedu.2023.104830",
    }),
    Reference("article", "scherer2016taking", {
        "author": "Scherer, Ronny",
        "title": "Taking a Future Perspective by Learning from the Past -- A Systematic "
                 "Review of Assessment Instruments That Aim to Measure Primary and "
                 "Secondary School Students' ICT Literacy",
        "journal": "Educational Research Review",
        "volume": "19",
        "pages": "58--84",
        "year": "2016",
        "doi": "10.1016/j.edurev.2016.05.002",
    }),
    Reference("article", "brooks1986robust", {
        "author": "Brooks, Rodney A.",
        "title": "A Robust Layered Control System for a Mobile Robot",
        "journal": "IEEE Journal on Robotics and Automation",
        "volume": "2",
        "number": "1",
        "pages": "14--23",
        "year": "1986",
        "doi": "10.1109/JRA.1986.1087032",
    }),
    Reference("article", "bristow2006survey", {
        "author": "Bristow, Douglas A. and Tharayil, Marina and Alleyne, Andrew G.",
        "title": "A Survey of Iterative Learning Control",
        "journal": "IEEE Control Systems Magazine",
        "volume": "26",
        "number": "3",
        "pages": "96--114",
        "year": "2006",
        "doi": "10.1109/MCS.2006.1636313",
    }),
    Reference("article", "olfati2004consensus", {
        "author": "Olfati-Saber, Reza and Murray, Richard M.",
        "title": "Consensus Problems in Networks of Agents with Switching Topology and Time-Delays",
        "journal": "IEEE Transactions on Automatic Control",
        "volume": "49",
        "number": "9",
        "pages": "1520--1533",
        "year": "2004",
        "doi": "10.1109/TAC.2004.834113",
    }),
    Reference("article", "brambilla2013swarm", {
        "author": "Brambilla, Manuele and Ferrante, Eliseo and Birattari, Mauro and Dorigo, Marco",
        "title": "Swarm Robotics: A Review from the Swarm Engineering Perspective",
        "journal": "Swarm Intelligence",
        "volume": "7",
        "number": "1",
        "pages": "1--41",
        "year": "2013",
        "doi": "10.1007/s11721-012-0075-2",
    }),
    Reference("article", "cloutier2010concept", {
        "author": "Cloutier, Robert and Muller, Gerrit and Verma, Dinesh and Nilchiani, "
                  "Roshanak and Hole, Eirik and Bone, Mary",
        "title": "The Concept of Reference Architectures",
        "journal": "Systems Engineering",
        "volume": "13",
        "number": "1",
        "pages": "14--27",
        "year": "2010",
        "doi": "10.1002/sys.20129",
    }),
    Reference("article", "poorter2012biomass", {
        "author": "Poorter, Hendrik and Niklas, Karl J. and Reich, Peter B. and Oleksyn, "
                  "Jacek and Poot, Pieter and Mommer, Liesje",
        "title": "Biomass Allocation to Leaves, Stems and Roots: Meta-Analyses of "
                 "Interspecific Variation and Environment Control",
        "journal": "New Phytologist",
        "volume": "193",
        "number": "1",
        "pages": "30--50",
        "year": "2012",
        "doi": "10.1111/j.1469-8137.2011.03952.x",
    }),

    # ========== Theses ==========
    Reference("phdthesis", "clarkson1985algorithms", {
        "author": "Clarkson, Kenneth Lee",
        "title": "Algorithms for Closest-Point Problems (Computational Geometry)",
        "school": "Stanford University",
        "address": "Stanford, CA",
        "year": "1985",
        "note": "AAT 8506171",
    }),
    Reference("phdthesis", "spector1983analysis", {
        "author": "Spector, Phil",
        "title": "Analysis of Long Time Series",
        "school": "Texas A&M University",
        "address": "College Station, TX",
        "year": "1983",
    }),
    Reference("mastersthesis", "gundaliya2000optimal", {
        "author": "Gundaliya, P. J.",
        "title": "Optimal Design of Bus Transit Network Using Genetic Algorithm",
        "school": "Indian Institute of Technology",
        "address": "Bombay, India",
        "year": "2000",
        "type": "M.Tech. Dissertation",
    }),
    Reference("mastersthesis", "carvalho2002epidemiologia", {
        "author": "Madeira de Carvalho, Luis Manuel",
        "title": "Epidemiologia e Controlo da Estrongilidose em Diferentes Sistemas "
                 "de Produção Equina em Portugal",
        "school": "Faculdade de Medicina Veterinária",
        "address": "Lisbon, Portugal",
        "year": "2002",
    }),
    Reference("phdthesis", "pieper1969kinematics", {
        "author": "Pieper, Donald L.",
        "title": "The Kinematics of Manipulators under Computer Control",
        "school": "Stanford University",
        "address": "Stanford, CA",
        "year": "1969",
    }),
    Reference("phdthesis", "brost1991analysis", {
        "author": "Brost, Randy C.",
        "title": "Analysis and Planning of Planar Robotic Manipulation Tasks",
        "school": "Carnegie Mellon University",
        "address": "Pittsburgh, PA",
        "year": "1991",
    }),
    Reference("mastersthesis", "lee2020design", {
        "author": "Lee, Minho",
        "title": "Design and Implementation of a Low-Cost IoT Sensor Node for Smart Agriculture",
        "school": "Seoul National University",
        "address": "Seoul, South Korea",
        "year": "2020",
        "type": "Master's thesis",
    }),
    Reference("phdthesis", "zhang2018deep", {
        "author": "Zhang, Wei",
        "title": "Deep Reinforcement Learning for Autonomous Navigation in Unknown Environments",
        "school": "Tsinghua University",
        "address": "Beijing, China",
        "year": "2018",
    }),

    # ========== Conference papers ==========
    Reference("inproceedings", "andler1979predicate", {
        "author": "Andler, Sten",
        "title": "Predicate Path Expressions",
        "booktitle": "Proceedings of the 6th ACM SIGACT-SIGPLAN Symposium on "
                     "Principles of Programming Languages",
        "series": "POPL '79",
        "pages": "226--236",
        "year": "1979",
        "address": "San Antonio, TX",
        "publisher": "ACM",
        "doi": "10.1145/567752.567774",
    }),
    Reference("inproceedings", "rodriguez2016development", {
        "author": "Rodriguez-de-Dios, Isabel and Igartua, Juan-José and "
                  "González-Vázquez, Alejandro",
        "title": "Development and Validation of a Digital Literacy Scale for Teenagers",
        "booktitle": "Proceedings of the Fourth International Conference on "
                     "Technological Ecosystems for Enhancing Multiculturality",
        "pages": "1067--1072",
        "year": "2016",
        "publisher": "ACM",
        "address": "New York",
        "doi": "10.1145/3012430.3012648",
    }),
    Reference("inproceedings", "stanoevska2017modeling", {
        "author": "Stanoevska-Slabeva, Katarina and others",
        "title": "Modeling and Measuring Social Media Literacy of Digital Natives "
                 "in the Example of the Lake Constance Region",
        "booktitle": 
        "Proceedings of the International Conference on Information Systems (ICIS 2017)",
        "year": "2017",
        "address": "Seoul, South Korea",
    }),
    Reference("inproceedings", "oller1991predictive", {
        "author": "Ollero, Anibal and Amidi, Omead",
        "title": "Predictive Path Tracking of Mobile Robots: Application to the CMU Navlab",
        "booktitle": 
        "Proceedings of the Fifth International Conference on Advanced Robotics (ICAR '91)",
        "pages": "1081--1086",
        "year": "1991",
        "address": "Pisa, Italy",
    }),
    Reference("inproceedings", "pratt1995series", {
        "author": "Pratt, Gill A. and Williamson, Matthew M.",
        "title": "Series Elastic Actuators",
        "booktitle": "Proceedings of the IEEE/RSJ International Conference on "
                     "Intelligent Robots and Systems",
        "pages": "399--406",
        "year": "1995",
        "address": "Pittsburgh, PA",
        "publisher": "IEEE",
    }),
    Reference("inproceedings", "riener2005patient", {
        "author": "Riener, Robert and Lünenburger, Lars and Jezernik, Saso and "
                  "Anderschitz, Martin and Colombo, Gery and Dietz, Volker",
        "title": "Patient-Cooperative Strategies for Robot-Aided Treadmill Training: "
                 "First Experimental Results",
        "booktitle": "IEEE Transactions on Neural Systems and Rehabilitation Engineering",
        "volume": "13",
        "number": "3",
        "pages": "380--394",
        "year": "2005",
    }),
    Reference("inproceedings", "rubenstein2014programmable", {
        "author": "Rubenstein, Michael and Cornejo, Alejandro and Nagpal, Radhika",
        "title": "Programmable Self-Assembly in a Thousand-Robot Swarm",
        "booktitle": "Science",
        "volume": "345",
        "number": "6198",
        "pages": "795--799",
        "year": "2014",
    }),
    Reference("inproceedings", "damaceno2022towards", {
        "author": "Damaceno, K. and Nakagawa, E. Y. and Braga, R.",
        "title": "Towards an Understanding of Technical Debt in Reference Architectures",
        "booktitle": "Proceedings of the Brazilian Symposium on Software Quality",
        "pages": "257--262",
        "year": "2022",
        "doi": "10.1145/3555228.3555270",
    }),
    Reference("inproceedings", "galster2011empirically", {
        "author": "Galster, Matthias and Avgeriou, Paris",
        "title": "Empirically-Grounded Reference Architectures: A Proposal",
        "booktitle": "Proceedings of the Joint ACM SIGSOFT Conference on Quality of "
                     "Software Architectures and ACM SIGSOFT Symposium on Architecting "
                     "Critical Systems (QoSA-ISARCS '11)",
        "pages": "153--158",
        "year": "2011",
        "publisher": "ACM",
        "doi": "10.1145/2000259.2000285",
    }),
    Reference("inproceedings", "doane1990expertise", {
        "author": "Doane, Stephanie M. and Pellegrino, James W. and Klatzky, Roberta L.",
        "title": "Expertise in a Computer Operating System: Conceptualization and Performance",
        "booktitle": "Human--Computer Interaction",
        "volume": "5",
        "number": "2",
        "pages": "267--304",
        "year": "1990",
    }),

    # ========== Technical reports ==========
    Reference("techreport", "harel1978logics", {
        "author": "Harel, David",
        "title": "Logics of Programs: Axiomatics and Descriptive Power",
        "institution": "Massachusetts Institute of Technology, Laboratory for Computer Science",
        "address": "Cambridge, MA",
        "year": "1978",
        "number": "MIT/LCS/TR-200",
    }),
    Reference("techreport", "kazman2000atam", {
        "author": "Kazman, Rick and Klein, Mark and Clements, Paul",
        "title": "ATAM: Method for Architecture Evaluation",
        "institution": "Software Engineering Institute, Carnegie Mellon University",
        "address": "Pittsburgh, PA",
        "year": "2000",
        "number": "CMU/SEI-2000-TR-004",
    }),
    Reference("techreport", "lobovikov2007world", {
        "author":
        "Lobovikov, Maxim and Paudel, Shyam and Piazza, Marco and Ren, Hong and Wu, Junqi",
        "title": "World Bamboo Resources: A Thematic Study Prepared in the Framework "
        "of the Global Forest Resources Assessment 2005",
        "institution": "Food and Agriculture Organization of the United Nations",
        "address": "Rome",
        "year": "2007",
        "type": "Non-Wood Forest Products Working Document",
        "number": "18",
    }),
    Reference("techreport", "lugt2009bamboo", {
        "author": "van der Lugt, Pablo and Vogtländer, Joost and Brezet, Han",
        "title": "Bamboo: A Sustainable Solution for Western Europe Design Cases, "
                 "LCAs and Land Use",
        "institution": "International Network for Bamboo and Rattan (INBAR)",
        "address": "Beijing, China",
        "year": "2009",
        "type": "Technical Report",
    }),
    Reference("techreport", "oecd2023shaping", {
        "author": "OECD",
        "title": "Shaping Digital Education: Enabling Factors for Quality, Equity and Efficiency",
        "institution": "OECD Publishing",
        "address": "Paris",
        "year": "2023",
        "doi": "10.1787/bac4dc9f-en",
    }),
    Reference("techreport", "reder2017european", {
        "author": "Reder, Christine",
        "title": "European Framework for the Digital Competence of Educators: DigCompEdu",
        "institution": "Publications Office of the European Union",
        "address": "Luxembourg",
        "year": "2017",
        "series": "EUR -- Scientific and Technical Research Series",
        "volume": "28775",
    }),
    Reference("techreport", "ictliteracy2002digital", {
        "author": "International ICT Literacy Panel",
        "title": "Digital Transformation: A Framework for ICT Literacy",
        "institution": "Educational Testing Service",
        "address": "Princeton, NJ",
        "year": "2002",
    }),
    Reference("techreport", "paudyal2022ecosystem", {
        "author": "Paudyal, Kiran and Yanxia, Li and Long, Trinh Thang and Adhikari, "
                  "Shyam and Lama, Sudarshan and Bhatta, Kishor Prasad",
        "title": "Ecosystem Services from Bamboo Forests: Key Findings, Lessons Learnt "
                 "and Call for Actions from Global Synthesis",
        "institution": "International Network for Bamboo and Rattan (INBAR)",
        "address": "Beijing, China",
        "year": "2022",
    }),
    Reference("techreport", "naithani2010genetic", {
        "author": "Naithani, S. and Pande, P. K.",
        "title": "Genetic Improvement and Conservation of Genetic Resources of Some "
                 "Economically Important Bamboo Species of North-Eastern India",
        "institution": "Forest Research Institute",
        "address": "Dehradun, India",
        "year": "2010",
        "type": "Report",
    }),
    Reference("techreport", "iso2019architecture", {
        "author": "ISO/IEC/IEEE",
        "title": "ISO/IEC/IEEE 42030:2019 -- Software, Systems and Enterprise -- "
                 "Architecture Evaluation Framework",
        "institution": "International Organization for Standardization",
        "address": "Geneva, Switzerland",
        "year": "2019",
    }),
]


def seed_demo_db():
    sql = text("SELECT citation_key FROM reference_entries")
    existing = {row[0] for row in db.session.execute(sql).fetchall()}

    db.session.commit()
    for ref in DEMO_REFERENCES:
        if ref.citation_key not in existing:
            add_reference(ref)


def seed_large_test_db():
    sql = text("SELECT citation_key FROM reference_entries")
    existing = {row[0] for row in db.session.execute(sql).fetchall()}

    db.session.commit()
    for ref in LARGE_TEST_REFERENCES:
        if ref.citation_key not in existing:
            add_reference(ref)

def reset_db():
    for table in tables():
        print(f"Clearing contents from table {table}")
        sql = text(f"DELETE FROM {table}")
        db.session.execute(sql)
    db.session.commit()

def tables():
    """Returns all table names from the database"""
    sql = text(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    )

    result = db.session.execute(sql)
    return [row[0] for row in result.fetchall()]

def setup_db():
    """
        Creating the database
        If database tables already exist, those are dropped before the creation
    """
    tables_in_db = tables()
    if len(tables_in_db) > 0:
        print(f"Tables exist, dropping: {', '.join(tables_in_db)}")
        for table in tables_in_db:
            sql = text(f"DROP TABLE {table}")
            db.session.execute(sql)
        db.session.commit()

    print("Creating database")

    # Read schema from schema.sql file
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    with open(schema_path, 'r', encoding="UTF-8") as f:
        schema_sql = f.read().strip()

    for stmt in schema_sql.split(';'):
        if stmt.strip():
            sql = text(stmt)
            db.session.execute(sql)
    db.session.commit()

    print("Database setup completed")

if __name__ == "__main__":
    with app.app_context():
        setup_db()
