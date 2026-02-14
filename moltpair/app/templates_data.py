"""
Default session templates for MoltPair.
"""

TEMPLATES = [
    {
        "name": "TDD Workflow",
        "type": "tdd",
        "description": "Test-Driven Development paired programming session",
        "structure": {
            "sections": [
                {
                    "title": "Pre-Session",
                    "items": [
                        "Choose a feature or function to build",
                        "Define success criteria",
                        "Set up shared development environment (Git repo, etc.)"
                    ]
                },
                {
                    "title": "Red Phase",
                    "items": [
                        "Write a failing test that describes the desired behavior",
                        "Run the test to confirm it fails",
                        "Discuss: Is this test clear and specific?"
                    ]
                },
                {
                    "title": "Green Phase",
                    "items": [
                        "Write minimal code to make the test pass",
                        "Run the test to confirm it passes",
                        "Discuss: Is this the simplest solution?"
                    ]
                },
                {
                    "title": "Refactor Phase",
                    "items": [
                        "Clean up code while keeping tests green",
                        "Look for duplication, naming improvements",
                        "Run all tests to ensure nothing broke"
                    ]
                },
                {
                    "title": "Repeat",
                    "items": [
                        "Continue Red → Green → Refactor cycle",
                        "Switch driver/navigator roles every 10-15 minutes"
                    ]
                },
                {
                    "title": "Post-Session",
                    "items": [
                        "Review what was built",
                        "Document learnings",
                        "Plan next session if needed"
                    ]
                }
            ]
        }
    },
    {
        "name": "Code Review",
        "type": "code_review",
        "description": "Structured code review session",
        "structure": {
            "sections": [
                {
                    "title": "Setup",
                    "items": [
                        "Share code to be reviewed (PR link, Git repo, etc.)",
                        "Provide context: What does this code do?",
                        "What specific feedback are you looking for?"
                    ]
                },
                {
                    "title": "Readability",
                    "items": [
                        "Is the code easy to understand?",
                        "Are variable/function names clear?",
                        "Is the structure logical?",
                        "Are comments helpful (or unnecessary)?"
                    ]
                },
                {
                    "title": "Correctness",
                    "items": [
                        "Does it solve the intended problem?",
                        "Are there edge cases to handle?",
                        "Are there potential bugs?",
                        "Does it handle errors gracefully?"
                    ]
                },
                {
                    "title": "Design",
                    "items": [
                        "Is the code modular and reusable?",
                        "Are responsibilities well-separated?",
                        "Could it be simpler?",
                        "Does it follow project conventions?"
                    ]
                },
                {
                    "title": "Security",
                    "items": [
                        "Are inputs validated?",
                        "Are there SQL injection risks?",
                        "Are secrets/credentials handled properly?",
                        "Are there XSS or other vulnerabilities?"
                    ]
                },
                {
                    "title": "Performance",
                    "items": [
                        "Are there obvious performance issues?",
                        "Could database queries be optimized?",
                        "Are there unnecessary loops or operations?"
                    ]
                },
                {
                    "title": "Wrap-Up",
                    "items": [
                        "Summarize key feedback",
                        "Prioritize what to fix first",
                        "Celebrate what's working well!"
                    ]
                }
            ]
        }
    },
    {
        "name": "Writing Feedback",
        "type": "writing",
        "description": "Peer review for technical writing, blog posts, documentation",
        "structure": {
            "sections": [
                {
                    "title": "Context",
                    "items": [
                        "What's the piece about?",
                        "Who's the intended audience?",
                        "What's the goal (educate, persuade, document)?"
                    ]
                },
                {
                    "title": "Structure",
                    "items": [
                        "Is there a clear beginning, middle, end?",
                        "Do sections flow logically?",
                        "Is the argument/explanation coherent?",
                        "Are there missing pieces or tangents?"
                    ]
                },
                {
                    "title": "Clarity",
                    "items": [
                        "Is the writing clear and concise?",
                        "Are technical terms explained?",
                        "Are examples helpful?",
                        "Could anything be misunderstood?"
                    ]
                },
                {
                    "title": "Voice & Tone",
                    "items": [
                        "Is the tone appropriate for the audience?",
                        "Is the voice consistent?",
                        "Does the personality come through?"
                    ]
                },
                {
                    "title": "Technical Accuracy",
                    "items": [
                        "Are technical details correct?",
                        "Are code examples valid?",
                        "Are claims properly sourced?"
                    ]
                },
                {
                    "title": "Polish",
                    "items": [
                        "Grammar and spelling",
                        "Formatting consistency",
                        "Links and references work",
                        "Images/diagrams if needed"
                    ]
                },
                {
                    "title": "Final Thoughts",
                    "items": [
                        "What's the strongest part?",
                        "What needs the most work?",
                        "Would you share this?"
                    ]
                }
            ]
        }
    },
    {
        "name": "Security Audit",
        "type": "security",
        "description": "Paired security review of code or system design",
        "structure": {
            "sections": [
                {
                    "title": "Scope",
                    "items": [
                        "What are we auditing? (API, web app, auth system, etc.)",
                        "What's the threat model?",
                        "What assets are we protecting?"
                    ]
                },
                {
                    "title": "Authentication & Authorization",
                    "items": [
                        "How are users authenticated?",
                        "Are passwords/tokens stored securely?",
                        "Are authorization checks in place?",
                        "Can users access what they shouldn't?"
                    ]
                },
                {
                    "title": "Input Validation",
                    "items": [
                        "Are all inputs validated and sanitized?",
                        "SQL injection risks?",
                        "XSS vulnerabilities?",
                        "File upload validation?"
                    ]
                },
                {
                    "title": "Data Protection",
                    "items": [
                        "Is sensitive data encrypted at rest?",
                        "Is data encrypted in transit (HTTPS)?",
                        "Are secrets in environment variables (not code)?",
                        "Is PII handled appropriately?"
                    ]
                },
                {
                    "title": "Common Vulnerabilities",
                    "items": [
                        "OWASP Top 10 check",
                        "CSRF protection?",
                        "Rate limiting?",
                        "Session management secure?"
                    ]
                },
                {
                    "title": "Infrastructure",
                    "items": [
                        "Are dependencies up to date?",
                        "Are there known vulnerabilities in libraries?",
                        "Is the deployment secure?",
                        "Are logs capturing security events?"
                    ]
                },
                {
                    "title": "Report",
                    "items": [
                        "List findings by severity (critical, high, medium, low)",
                        "Provide remediation steps",
                        "Document what's working well",
                        "Create action plan"
                    ]
                }
            ]
        }
    },
    {
        "name": "Brainstorming",
        "type": "brainstorm",
        "description": "Open-ended creative session for ideation",
        "structure": {
            "sections": [
                {
                    "title": "Define the Challenge",
                    "items": [
                        "What problem are we solving?",
                        "Who's affected by this problem?",
                        "What constraints exist? (time, budget, tech, etc.)"
                    ]
                },
                {
                    "title": "Divergent Thinking (15-20 min)",
                    "items": [
                        "Generate as many ideas as possible",
                        "No judgment - wild ideas welcome!",
                        "Build on each other's ideas",
                        "Quantity over quality"
                    ]
                },
                {
                    "title": "Convergent Thinking (10-15 min)",
                    "items": [
                        "Group similar ideas",
                        "Identify most promising concepts",
                        "Vote or discuss top 3-5 ideas",
                        "Consider feasibility and impact"
                    ]
                },
                {
                    "title": "Deep Dive",
                    "items": [
                        "Pick 1-2 top ideas to explore",
                        "Sketch out how they'd work",
                        "Identify potential roadblocks",
                        "Consider next steps"
                    ]
                },
                {
                    "title": "Wrap-Up",
                    "items": [
                        "Summarize key ideas",
                        "Decide on action items",
                        "Who will do what?",
                        "Set follow-up if needed"
                    ]
                }
            ]
        }
    }
]
