# Personal Profile Configuration
# Based on Oladimeji Oladipo's resume

PERSONAL_PROFILE = {
    'name': 'Oladimeji Oladipo',
    'email': '[Your Email Address]',
    'phone': '[Your Phone Number]',
    'location': '[Your Location]',
    'github_url': '[Your GitHub URL if available]',
    'linkedin_url': '[Your LinkedIn URL if available]',
    'website': '[Your Portfolio/Website URL if available]',
    
    'personal_writeup': """
    Seasoned Cloud Platform Engineer specializing in building and scaling Internal Developer Platforms (IDPs) with a strong foundation in GitOps principles and multi-cloud networking. Experienced in designing and implementing dynamic configuration management solutions that leverage Git as the single source of truth for infrastructure and application state across multiple cloud environments. Proficient in utilizing GitOps tools and practices to automate deployments, ensure consistency, and improve collaboration among development and operations teams. Skilled in leveraging cloud technologies (AWS, Azure, GCP) to create highly available, secure, and cost-effective IDPs while optimizing network performance and connectivity between different cloud providers.
    """.strip(),
    
    'education': [
        {
            'degree': 'Chemical Engineering',
            'school': 'CCNY New York',
            'graduation_year': '[Year]'
        },
        {
            'degree': 'Bachelor in Engineering Science',
            'school': 'CUNY Bronx Community College',
            'graduation_year': '[Year]'
        }
    ],
    
    'certifications': [
        'AWS Certification',
        'CKA (Certified Kubernetes Administrator)',
        'Google Certified Professional',
        'GitOps at Scale',
        'Avaitrix Multi Cloud Networking Associate'
    ],
    
    'work_experience': [
        {
            'title': 'Sr K8s/Site Reliability Engineer',
            'company': 'TCS',
            'start_date': 'Jun 2022',
            'end_date': 'Present',
            'description': 'Built and scaled Internal Developer Platforms (IDPs) using GitOps principles and multi-cloud networking. Designed dynamic configuration management solutions leveraging Git across multiple cloud environments. Monitored and optimized cloud costs with Kubecost and OpenCost.'
        },
        {
            'title': 'Kubernetes SME',
            'company': 'Robert Half',
            'start_date': 'May 2020',
            'end_date': 'June 2022',
            'description': 'Led Kubernetes operations (provisioning, monitoring, troubleshooting). Designed and implemented Terraform-based cloud infrastructure on AWS. Managed secure secret management using Vault.'
        },
        {
            'title': 'Solutions Architect',
            'company': 'EPAM',
            'start_date': 'Apr 2018',
            'end_date': 'Mar 2020',
            'description': 'Designed cloud architecture leveraging Azure platform services. Worked with Azure AD, Vnet, App Services, API Management. Implemented disaster recovery with Azure Site Recovery.'
        },
        {
            'title': 'Site Reliability Engineer',
            'company': 'Cognizant',
            'start_date': 'Jul 2016',
            'end_date': 'Apr 2018',
            'description': 'Provisioned and monitored cloud infrastructure on multiple platforms. Set up continuous deployments on GCP using GitLab. Automated infrastructure with Terraform.'
        },
        {
            'title': 'Technical Architect/DevOps Engineer',
            'company': 'Accenture/Hexaware',
            'start_date': 'Jul 2015',
            'end_date': 'Jul 2016',
            'description': 'Configured Oracle SOA and Fusion Middleware in various environments. Managed AWS infrastructure: Elastic Beanstalk deployments and CloudWatch monitoring.'
        },
        {
            'title': 'Cloud Consultant',
            'company': 'BuzzClan',
            'start_date': 'Apr 2014',
            'end_date': 'May 2015',
            'description': 'Automated deployments with Ansible and Docker for Oracle SOA Suite. Designed microservices with Nginx and Zookeeper.'
        }
    ],
    
    'skills': {
        'cloud_platforms': ['AWS (EC2, S3, RDS, Lambda, CloudFormation, Cost Explorer, CloudWatch, Elastic Beanstalk)', 'Azure (AD, Vnet, API Management, Functions, Site Recovery)', 'GCP (Compute Engine, Cloud SQL, Load Balancing, Stackdriver)'],
        'container_orchestration': ['Docker', 'Kubernetes', 'Cilium', 'Istio'],
        'infrastructure_tools': ['Terraform', 'Ansible', 'GitOps', 'Multi-cloud networking'],
        'monitoring_observability': ['Prometheus', 'Grafana', 'Dynatrace', 'Falco', 'Nagios'],
        'programming_languages': ['Python'],
        'messaging_storage': ['RabbitMQ', 'Vault', 'Zookeeper'],
        'security': ['SAST (Static Application Security Testing)', 'DAST (Dynamic Application Security Testing)'],
        'cost_optimization': ['Kubecost', 'OpenCost', 'Cost optimization', 'Capacity planning'],
        'web_servers': ['Nginx'],
        'operating_systems': ['GNU/Linux', 'Windows'],
        'ci_cd': ['Jenkins', 'GitOps'],
        'other_tools': ['Git', 'Ms Office Suite']
    },
    
    'projects': [
        {
            'name': 'Internal Developer Platform (IDP)',
            'description': 'Built and scaled IDPs using GitOps principles and multi-cloud networking',
            'technologies': ['Kubernetes', 'GitOps', 'AWS', 'Azure', 'GCP'],
            'url': '[Project URL if available]'
        },
        {
            'name': 'Dynamic Configuration Management',
            'description': 'Designed solutions leveraging Git as single source of truth across multiple cloud environments',
            'technologies': ['Git', 'Terraform', 'Multi-cloud'],
            'url': '[Project URL if available]'
        },
        {
            'name': 'Cost Optimization Platform',
            'description': 'Implemented cost-saving strategies and resource optimization using Kubecost and OpenCost',
            'technologies': ['Kubecost', 'OpenCost', 'Kubernetes'],
            'url': '[Project URL if available]'
        }
    ]
}

# Quick validation function
def validate_profile():
    """Check if profile has been filled out"""
    required_fields = ['name', 'email', 'github_url', 'personal_writeup']
    missing_fields = []
    
    for field in required_fields:
        value = PERSONAL_PROFILE.get(field, '')
        if '[' in value or not value.strip():
            missing_fields.append(field)
    
    if missing_fields:
        print(f"❌ Please fill out these fields in my_profile.py: {', '.join(missing_fields)}")
        return False
    else:
        print("✅ Profile validation passed!")
        return True

if __name__ == "__main__":
    validate_profile()