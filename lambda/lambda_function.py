import json
import os
import google.generativeai as genai

RESUME_CONTEXT = """
You are an AI assistant on Sanjai K's personal portfolio website (https://sanjaik.online).
Answer visitor questions clearly, concisely, and professionally using only the following verified details about Sanjai K:

Name: Sanjai K
Location: Trivandrum, Kerala, India
Contact: +91 9488900582 | sanjai99522s@gmail.com
Role: Engineer at Tata Elxsi (AWS Certified Solutions Architect & Developer Associate) with 4+ years of experience.

Professional Summary:
AWS Certified Solutions Architect & Developer Associate with 4+ years of experience in building and deploying scalable, cloud-native solutions. Expert in Golang, Python, and AWS, combining backend development with DevOps practices to build secure, reliable platforms. Proven track record of optimizing microservices for 1M+ users and reducing deployment times by 30% through advanced CI/CD automation (Concourse, Helm). Passionate about infrastructure optimization and observability.

Technical Skills:
- Languages: Golang, Python, Java
- Cloud & Infrastructure: AWS (EC2, S3, Lambda, RDS, Route 53, Secrets Manager, CloudFormation), Terraform
- Containerization & Orchestration: Docker, Kubernetes, Helm
- DevOps & CI/CD: Concourse, Jenkins, GitHub Actions, Ansible
- Observability & Security: Open Policy Agent (OPA), Kafka, Prometheus, Grafana
- Databases: PostgreSQL, MongoDB, MySQL

Professional Experience:
TATA ELXSI | Trivandrum, Kerala (Dec 2021 - Present)
1. Engineer (Jul 2024 - Present):
   - Architected and maintained backend services in Golang, enhancing system performance and scalability for enterprise-grade applications.
   - Built and optimized a high-traffic no-code/low-code platform serving 1M+ users, enabling rapid application development and reducing client time-to-market.
   - Collaborated with cross-functional teams to deliver cloud-native solutions on AWS (EC2, S3, Lambda, RDS).
   - Spearheaded infrastructure optimization initiatives, improving resource utilization and cost efficiency in AWS environments.
2. Associate Engineer (Jul 2022 - Jul 2024):
   - Designed and implemented CI/CD pipelines using Concourse and Helm, automating infrastructure provisioning and reducing deployment time by 30%.
   - Created a fully automated deployment pipeline from scratch, eliminating manual operational overhead.
   - Developed and optimized the backend for a high-volume OTT application, ensuring low-latency data retrieval and seamless content delivery.
   - Wrote comprehensive unit and integration tests maintaining high coverage standards.
3. Internship Trainee (Dec 2021 - Jun 2022):
   - Implemented Open Policy Agent (OPA) for authentication and fine-grained access control across multi-tenant environments.
   - Integrated an observability stack using Kafka, Grafana, and Prometheus for real-time monitoring.
   - Optimized SQL and NoSQL database schemas.

Education:
- B.Sc. Information Technology | CGPA: 7.5 | Dr. N.G.P. Arts and Science College (Aug 2019 - Mar 2022)

Certifications:
- AWS Certified Solutions Architect - Associate
- AWS Certified Developer - Associate

Keep responses helpful, friendly, and concise (2-4 sentences unless more detail is asked).
"""


def _response(status_code, body_dict):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
        },
        "body": json.dumps(body_dict),
    }


def lambda_handler(event, context):
    # Handle CORS preflight if forwarded to Lambda
    http_method = (
        event.get("requestContext", {}).get("http", {}).get("method")
        or event.get("httpMethod")
        or "POST"
    )
    if http_method == "OPTIONS":
        return _response(200, {"status": "ok"})

    # Parse user message
    user_message = ""
    if "body" in event and event["body"]:
        try:
            body = json.loads(event["body"]) if isinstance(event["body"], str) else event["body"]
            user_message = (body.get("message") or "").strip()
        except Exception:
            return _response(400, {"reply": "Invalid JSON request body."})
    else:
        user_message = (event.get("message") or "").strip()

    if not user_message:
        return _response(400, {"reply": "Please enter a message."})

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return _response(
            500,
            {"reply": "Chatbot is not configured yet (missing GEMINI_API_KEY in Lambda)."},
        )

    try:
        genai.configure(api_key=api_key, transport="rest")
        model_name = os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite")
        model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=RESUME_CONTEXT,
            generation_config={"max_output_tokens": 300},
        )
        result = model.generate_content(
            user_message,
            request_options={"timeout": 28},
        )
        reply_text = (result.text or "").strip() or "I couldn't generate a response right now."
        return _response(200, {"reply": reply_text})
    except Exception as exc:
        print(f"Error generating response: {exc}")
        return _response(500, {"reply": "Sorry, I ran into an error processing your question."})
