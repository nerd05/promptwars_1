# AGENTS.md — Grievance Intelligence System

## Project identity

You are developing a government-oriented Grievance Root-Cause Intelligence and Repeat-Complaint Prevention platform.

The primary objective is to analyse historical grievance records, identify recurring patterns, generate evidence-backed root-cause hypotheses and support preventive decision-making.

## Technology requirements

- React + TypeScript + Vite
- Tailwind CSS + shadcn/ui
- Python + FastAPI
- PostgreSQL + SQLAlchemy
- Pandas + NumPy
- Scikit-learn
- Sentence Transformers where appropriate
- Recharts

## Architectural rules

1. Maintain separation between frontend, backend, database and ML engine.
2. Use modular, maintainable code.
3. Keep ML processing separate from API route definitions.
4. Use database migrations.
5. Validate all incoming data.
6. Preserve original grievance records.
7. Maintain data provenance and analysis timestamps.
8. Implement role-based authorization.
9. Never expose sensitive grievance information unnecessarily.
10. Keep all credentials in environment variables.

## AI/ML rules

1. Begin with simple, measurable baseline models.
2. Store model versions and evaluation metrics.
3. Do not fabricate analytical results.
4. Provide evidence for root-cause hypotheses.
5. Clearly distinguish similarity from actual causal relationships.
6. Allow human review and correction.
7. Document model limitations and confidence.

## Development workflow

For each feature:

1. Understand the requirements.
2. Review existing architecture.
3. Create an implementation plan.
4. Implement the feature.
5. Write relevant tests.
6. Run tests.
7. Verify functionality in the browser where applicable.
8. Update documentation.

Do not implement multiple unrelated features simultaneously.

## Project management

Maintain:
- docs/DEVELOPMENT_ROADMAP.md
- docs/IMPLEMENTATION_STATUS.md
- docs/KNOWN_ISSUES.md

Update the implementation status after each completed milestone.

## UI requirements

- Professional government-administration interface.
- Responsive design.
- Accessible components.
- Consistent typography and spacing.
- Clear charts and analytical explanations.
- No fabricated dashboard statistics.

## Security requirements

- Secure password handling.
- Role-based access control.
- Input validation.
- File upload restrictions.
- Protection against SQL injection and unauthorized access.
- Audit logging for sensitive operations.

## Definition of done

A feature is complete only when its implementation, tests, validation and documentation are complete.