'''
Author:     Sai Vignesh Golla
LinkedIn:   https://www.linkedin.com/in/saivigneshgolla/

Copyright (C) 2024 Sai Vignesh Golla

License:    GNU Affero General Public License
            https://www.gnu.org/licenses/agpl-3.0.en.html
            
GitHub:     https://github.com/GodsScion/Auto_job_applier_linkedIn

Support me: https://github.com/sponsors/GodsScion

version:    26.01.20.5.08
'''


###################################################### APPLICATION INPUTS ######################################################


# >>>>>>>>>>> Easy Apply Questions & Inputs <<<<<<<<<<<

# Give an relative path of your default resume to be uploaded. If file in not found, will continue using your previously uploaded resume in LinkedIn.
default_resume_path = "all resumes/default/Ramesh_Avula_Devops_Resume.pdf"

# What do you want to answer for questions that ask about years of experience you have, this is different from current_experience? 
years_of_experience = "1.7"        # Actual experience
years_of_experience_numeric = "2"  # Use on forms that do not accept decimals (e.g. 1.7)

# Skills to mention when companies ask (resume-aligned)
skills_list = "DevOps, AWS, AWS EC2, AWS VPC, AWS IAM, AWS S3, AWS ELB, AWS Route 53, AWS Auto Scaling, AWS EBS, AWS RDS, AWS MGN, GCP, Google Compute Engine, GCP VPC, GCP Load Balancer, Google Cloud Storage, Jenkins, CI/CD, Git, GitHub, Maven, Docker, Kubernetes, Terraform, Ansible, Python, Bash, Shell Scripting, SonarQube, Trivy, CloudWatch, Prometheus, Grafana, Nagios, Linux, RHEL, CentOS, Ubuntu, Windows, MySQL, Apache Tomcat, Apache HTTP Server, Nginx, Infrastructure as Code, Cloud Infrastructure, Cloud Migration, AWS Migration, Server Migration, Data Migration, Containerization, Container Orchestration, Application Deployment, Production Support, Disaster Recovery, Monitoring, Observability, SSL Certificate Management, Agile, Scrum"

# Last working day (if asked on application forms)
last_working_day = "27/07/2026"

# Do you need visa sponsorship now or in future?
require_visa = "No"               # "Yes" or "No"

# What is the link to your portfolio website, leave it empty as "", if you want to leave this question unanswered
website = ""                        # "www.example.bio" or "" and so on....

# Please provide the link to your LinkedIn profile.
linkedIn = "https://www.linkedin.com/in/ramesh-avula-devops/"       # "https://www.linkedin.com/in/example" or "" and so on...

# Email used on external company application forms (Greenhouse, Lever, etc.)
application_email = "ramesh.avula.devops@gmail.com"

# What is the status of your citizenship? # If left empty as "", tool will not answer the question. However, note that some companies make it compulsory to be answered
# Valid options are: "U.S. Citizen/Permanent Resident", "Non-citizen allowed to work for any employer", "Non-citizen allowed to work for current employer", "Non-citizen seeking work authorization", "Canadian Citizen/Permanent Resident" or "Other"
us_citizenship = "Other"



## SOME ANNOYING QUESTIONS BY COMPANIES 🫠 ##

# What to enter in your desired salary question (American and European), What is your expected CTC (South Asian and others)?, only enter in numbers as some companies only allow numbers,
desired_salary = 700000          # 6-8 LPA expected (using 7 LPA as default answer)
'''
Note: If question has the word "lakhs" in it (Example: What is your expected CTC in lakhs), 
then it will add '.' before last 5 digits and answer. Examples: 
* 2400000 will be answered as "24.00"
* 850000 will be answered as "8.50"
And if asked in months, then it will divide by 12 and answer. Examples:
* 2400000 will be answered as "200000"
* 850000 will be answered as "70833"
'''

# What is your current CTC? Some companies make it compulsory to be answered in numbers...
current_ctc = 252000            # 2.52 LPA current
'''
Note: If question has the word "lakhs" in it (Example: What is your current CTC in lakhs), 
then it will add '.' before last 5 digits and answer. Examples: 
* 2400000 will be answered as "24.00"
* 850000 will be answered as "8.50"
# And if asked in months, then it will divide by 12 and answer. Examples:
# * 2400000 will be answered as "200000"
# * 850000 will be answered as "70833"
'''

# (In Development) # Currency of salaries you mentioned. Companies that allow string inputs will add this tag to the end of numbers. Eg: 
# currency = "INR"                 # "USD", "INR", "EUR", etc.

# What is your notice period in days?
notice_period = 0                    # Immediate joiner
'''
Note: If question has 'month' or 'week' in it (Example: What is your notice period in months), 
then it will divide by 30 or 7 and answer respectively. Examples:
* For notice_period = 66:
  - "66" OR "2" if asked in months OR "9" if asked in weeks
* For notice_period = 15:"
  - "15" OR "0" if asked in months OR "2" if asked in weeks
* For notice_period = 0:
  - "0" OR "0" if asked in months OR "0" if asked in weeks
'''

# Your LinkedIn headline in quotes Eg: "Software Engineer @ Google, Masters in Computer Science", "Recent Grad Student @ MIT, Computer Science"
linkedin_headline = "Associate DevOps Engineer | AWS & Cloud Infrastructure | CI/CD Automation | 1.7 Years Experience" # "Headline" or "" to leave this question unanswered

# Your summary in quotes, use \n to add line breaks if using single quotes "Summary".You can skip \n if using triple quotes """Summary"""
linkedin_summary = """
Associate DevOps Engineer with 1.7 years of experience in AWS, GCP, CI/CD automation, Docker, Kubernetes, Terraform, Ansible, and Jenkins.
Experienced in cloud infrastructure, production support, monitoring, and secure scalable deployments across India.
"""

'''
Note: If left empty as "", the tool will not answer the question. However, note that some companies make it compulsory to be answered. Use \n to add line breaks.
''' 

# Your cover letter in quotes, use \n to add line breaks if using single quotes "Cover Letter".You can skip \n if using triple quotes """Cover Letter""" (This question makes sense though)
cover_letter = """
I am Ramesh Avula, an Associate DevOps Engineer with 1.7 years of experience in AWS, GCP, CI/CD, Docker, Kubernetes, Terraform, and Jenkins.
My current CTC is 2.52 LPA and I am looking for opportunities in the range of 6-8 LPA. I am open to roles anywhere in India and excited to contribute to your team.
"""
##> ------ Dheeraj Deshwal : dheeraj9811 Email:dheeraj20194@iiitd.ac.in/dheerajdeshwal9811@gmail.com - Feature ------

# Your user_information_all letter in quotes, use \n to add line breaks if using single quotes "user_information_all".You can skip \n if using triple quotes """user_information_all""" (This question makes sense though)
# We use this to pass to AI to generate answer from information , Assuing Information contians eg: resume  all the information like name, experience, skills, Country, any illness etc. 
user_information_all ="""
Name: Ramesh Avula
Role: Associate DevOps Engineer
Experience: 1.7 years (enter 2 years on numeric-only forms)
Skills: DevOps, AWS, AWS EC2, AWS VPC, AWS IAM, AWS S3, AWS ELB, AWS Route 53, AWS Auto Scaling, AWS EBS, AWS RDS, AWS MGN, GCP, Google Compute Engine, GCP VPC, GCP Load Balancer, Google Cloud Storage, Jenkins, CI/CD, Git, GitHub, Maven, Docker, Kubernetes, Terraform, Ansible, Python, Bash, Shell Scripting, SonarQube, Trivy, CloudWatch, Prometheus, Grafana, Nagios, Linux, RHEL, CentOS, Ubuntu, Windows, MySQL, Apache Tomcat, Apache HTTP Server, Nginx, Infrastructure as Code, Cloud Infrastructure, Cloud Migration, AWS Migration, Server Migration, Data Migration, Containerization, Container Orchestration, Application Deployment, Production Support, Disaster Recovery, Monitoring, Observability, SSL Certificate Management, Agile, Scrum
Current CTC: 2.52 LPA
Expected CTC: 6-8 LPA
Notice period: Immediate joiner (0 days)
Last working day: 27/07/2026
Location preference: India (anywhere)
Email: ramesh.avula.devops@gmail.com
Phone: +91-7997486645
LinkedIn: https://www.linkedin.com/in/ramesh-avula-devops/
Recent employer: Spoors Technology Solutions India Pvt Ltd
Certifications: AWS Certified Cloud Practitioner, Google Cloud Associate Cloud Engineer
Resume: Ramesh_Avula_Devops_Resume.pdf
Target roles only: Cloud Engineer, DevOps Engineer, DevSecOps Engineer, Cloud Security Engineer, Cloud Support Engineer, DevOps Support Engineer
"""
##<
'''
Note: If left empty as "", the tool will not answer the question. However, note that some companies make it compulsory to be answered. Use \n to add line breaks.
''' 

# Name of your most recent employer
recent_employer = "Spoors Technology Solutions India Pvt Ltd" # "", "Lala Company", "Google", "Snowflake", "Databricks"

# Example question: "On a scale of 1-10 how much experience do you have building web or mobile applications? 1 being very little or only in school, 10 being that you have built and launched applications to real users"
confidence_level = "6"             # Any number between "1" to "10" including 1 and 10, put it in quotes ""
##



# >>>>>>>>>>> RELATED SETTINGS <<<<<<<<<<<

## Allow Manual Inputs
# Should the tool pause before every submit application during easy apply to let you check the information?
pause_before_submit = False         # True or False, Note: True or False are case-sensitive
'''
Note: Will be treated as False if `run_in_background = True`
'''

# Should the tool pause if it needs help in answering questions during easy apply?
# Note: If set as False will answer randomly...
pause_at_failed_question = False    # True or False, Note: True or False are case-sensitive
'''
Note: Will be treated as False if `run_in_background = True`
'''
##

# Do you want to overwrite previous answers?
overwrite_previous_answers = False # True or False, Note: True or False are case-sensitive







############################################################################################################
'''
THANK YOU for using my tool 😊! Wishing you the best in your job hunt 🙌🏻!

Sharing is caring! If you found this tool helpful, please share it with your peers 🥺. Your support keeps this project alive.

Support my work on <PATREON_LINK>. Together, we can help more job seekers.

As an independent developer, I pour my heart and soul into creating tools like this, driven by the genuine desire to make a positive impact.

Your support, whether through donations big or small or simply spreading the word, means the world to me and helps keep this project alive and thriving.

Gratefully yours 🙏🏻,
Sai Vignesh Golla
'''
############################################################################################################