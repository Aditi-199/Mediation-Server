# TODO: Merge all skills into "Core Skills" & remove "Supportive Skills" column

## Steps
- [x] 1. Explore codebase (read all relevant files)
- [x] 2. Confirm plan with user
- [ ] 3. `src/lib/skills.ts` — merge supportive into core, return empty supportive
- [ ] 4. `src/lib/exporters.ts` — remove "Supportive Skills" column from OUTPUT_COLUMNS
- [ ] 5. `src/lib/matching.ts` — merge resume.supportiveSkills into coreSkills, set supportiveSkills=""
- [ ] 6. `src/lib/store.ts` — merge ai+fallback supportiveSkills into coreSkills, set supportiveSkills=[]
- [ ] 7. `src/lib/ai-extract.functions.ts` — update AI instructions to return all skills in coreSkills
- [ ] 8. `src/components/CandidateTable.tsx` — remove "Supportive skills" row from detail sheet
- [ ] 9. `python/resume_parser.py` — make extract_professional_skills put all skills in core
- [ ] 10. `python/resume_pipeline.py` — remove "Supportive Skills" column from Excel headers
- [ ] 11. Run build/typecheck to verify
