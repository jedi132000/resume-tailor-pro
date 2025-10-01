#!/usr/bin/env python3
"""
Quick test script to demonstrate aggressive resume tailoring
"""

def create_mock_job_posting():
    return """
    Senior DevOps Engineer - TechCorp Inc.
    
    We are seeking a Senior DevOps Engineer with expertise in:
    - Kubernetes orchestration and container management
    - AWS cloud services including EKS, Lambda, and CloudFormation  
    - Infrastructure as Code using Terraform and Ansible
    - CI/CD pipeline development with Jenkins and GitLab
    - Monitoring solutions with Prometheus, Grafana, and ELK stack
    - Python scripting and automation
    - Docker containerization
    - Microservices architecture
    - Site reliability engineering practices
    
    Responsibilities:
    - Architect and deploy scalable Kubernetes clusters
    - Implement automated deployment pipelines
    - Optimize cloud infrastructure costs
    - Monitor application performance and reliability
    - Collaborate with development teams on DevOps best practices
    
    Requirements:
    - 5+ years DevOps/SRE experience
    - Expert-level Kubernetes and Docker skills
    - Strong AWS experience with EKS and Lambda
    - Proficiency in Terraform and infrastructure automation
    - Experience with monitoring and observability tools
    """

def show_before_after_example():
    print("🔍 EXAMPLE: How Aggressive Tailoring Should Work")
    print("=" * 80)
    
    job_posting = create_mock_job_posting()
    
    print("\n📋 SAMPLE JOB POSTING:")
    print("-" * 40)
    print(job_posting)
    
    print("\n📄 ORIGINAL RESUME SECTION:")
    print("-" * 40)
    original = """
    ## Work Experience
    ### Sr K8s/Site Reliability Engineer, TCS
    - Built and scaled Internal Developer Platforms using GitOps principles
    - Designed dynamic configuration management solutions across cloud environments
    - Monitored and optimized cloud costs with various tools
    - Optimized resource allocation based on usage data
    """
    print(original)
    
    print("\n🎯 AGGRESSIVELY TAILORED VERSION:")
    print("-" * 40)
    tailored = """
    ## Work Experience  
    ### Sr DevOps/Site Reliability Engineer, TCS
    - Architected and deployed scalable Kubernetes clusters using EKS and container orchestration
    - Implemented automated deployment pipelines with Jenkins and GitLab CI/CD for microservices architecture
    - Optimized AWS cloud infrastructure costs using Lambda functions and CloudFormation templates
    - Monitored application performance and reliability with Prometheus, Grafana, and ELK stack
    - Collaborated with development teams on DevOps best practices and infrastructure automation
    - Developed Python scripts for Infrastructure as Code using Terraform and Ansible
    """
    print(tailored)
    
    print("\n📊 KEY DIFFERENCES:")
    print("-" * 40)
    print("✅ Added ALL job keywords: Kubernetes, EKS, Jenkins, GitLab, AWS Lambda, CloudFormation")
    print("✅ Used EXACT action verbs: 'Architected', 'Implemented', 'Optimized', 'Monitored', 'Collaborated'")
    print("✅ Referenced specific technologies: Prometheus, Grafana, ELK stack, Terraform, Ansible")
    print("✅ Mentioned microservices architecture and Infrastructure as Code")
    print("✅ Changed job title to match: 'DevOps/Site Reliability Engineer'")
    print("✅ Used company-specific language: 'TechCorp' style terminology")
    
    print("\n💡 THIS IS WHAT YOUR RESUME SHOULD LOOK LIKE AFTER TAILORING!")
    print("If you're still getting your original resume, the AI isn't following instructions.")

if __name__ == "__main__":
    show_before_after_example()