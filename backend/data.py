# (title, company, location, type, min_exp_years, salary_min_lpa, salary_max_lpa, skills, description)
RAW = [
("Python Backend Intern","Nimbus Labs","Bhubaneswar","Internship",0,3,5,["python","fastapi","sql","git"],"Build REST APIs and background jobs for a logistics platform. You will write tests, work with PostgreSQL and ship weekly."),
("Machine Learning Engineer","Kriya AI","Bengaluru","Full-time",2,18,30,["python","pytorch","machine learning","docker","sql"],"Train and deploy ranking and classification models. Own the pipeline from feature engineering to production monitoring."),
("React Frontend Developer","Pixelforge","Remote","Full-time",1,10,18,["react","javascript","css","typescript","git"],"Craft fast, accessible interfaces for a design tool. Work closely with designers on animations and component libraries."),
("Java Spring Boot Developer","Finverse","Hyderabad","Full-time",2,12,22,["java","spring boot","sql","docker","microservices"],"Develop payment microservices with Spring Boot and Kafka. Focus on reliability, security and clean architecture."),
("FPGA Design Engineer","Silicore","Bengaluru","Full-time",1,12,24,["fpga","verilog","vhdl","embedded","python"],"Design and verify RTL for cryptographic accelerators. Experience with Xilinx tools and timing closure is valued."),
("Data Analyst Intern","Insightly","Remote","Internship",0,2,4,["python","sql","excel","power bi","statistics"],"Clean datasets, build dashboards and present weekly findings to product teams."),
("Full Stack Developer","BiteBox","Pune","Full-time",1,9,16,["react","node","mongodb","javascript","docker"],"Build ordering and delivery tracking features for a food platform, from database to UI."),
("Embedded Systems Engineer","Voltra","Bhubaneswar","Full-time",1,8,15,["c","c++","embedded","rtos","python"],"Write firmware for IoT energy meters. Debug on hardware, work with sensors and low power protocols."),
("DevOps Engineer","Cloudkin","Mumbai","Full-time",3,16,28,["docker","kubernetes","aws","terraform","linux"],"Run CI/CD and infrastructure as code for a fast growing SaaS. Improve observability and cost."),
("NLP Research Intern","Lexica","Remote","Internship",0,3,6,["python","nlp","pytorch","machine learning","git"],"Experiment with retrieval augmented generation and embeddings. Write up results and open source tools."),
("Cybersecurity Analyst","Shieldly","Hyderabad","Full-time",2,10,20,["security","linux","python","networking","siem"],"Monitor alerts, investigate incidents and harden systems. Hardware and side channel knowledge is a plus."),
("UI/UX Designer","Pixelforge","Remote","Contract",1,8,14,["figma","css","prototyping","user research"],"Design flows and polished interfaces for web apps. Run quick usability tests with real users."),
("Flask Developer","Healio","Bhubaneswar","Full-time",1,6,11,["python","flask","sql","docker","twilio"],"Build chatbot and messaging backends for a healthcare startup, including WhatsApp and SMS integrations."),
("Computer Vision Engineer","Retinex","Bengaluru","Full-time",2,16,28,["python","opencv","pytorch","machine learning","docker"],"Develop medical imaging models for early cancer detection and ship them to clinics."),
("Software Engineering Apprentice","Deutsche Tech","Mumbai","Internship",0,4,7,["java","sql","git","problem solving","react"],"A structured apprenticeship in banking technology with mentors, rotations and real delivery work."),
("Backend Engineer","Orbit Pay","Remote","Contract",3,20,35,["java","spring boot","aws","kafka","sql"],"Scale transaction services and design resilient APIs for millions of daily payments."),
]
import random
_r = random.Random(7)
_CO = ["Nimbus Labs","Kriya AI","Pixelforge","Finverse","Silicore","Insightly","BiteBox","Voltra","Cloudkin","Lexica","Shieldly","Healio","Retinex","Orbit Pay","Zenith Soft","Utkal Tech","Konark Digital"]
_LOC = ["Bhubaneswar","Bengaluru","Hyderabad","Pune","Remote","Mumbai","Chennai","Delhi NCR"]
for _n in range(48):
    _b = list(RAW[_n % 16]); _b[1] = _r.choice(_CO); _b[2] = _r.choice(_LOC); _d = _r.randint(-1, 3)
    _b[5] = max(1, _b[5] + _d); _b[6] = max(_b[6] + _d, _b[5] + 2); RAW.append(tuple(_b))
KEYS = ["title","company","location","type","exp","salary_min","salary_max","skills","desc"]
JOBS = [dict(zip(KEYS, r), id=i + 1, url="#", posted=f"{(i * 2) % 14 + 1}d ago") for i, r in enumerate(RAW)]
