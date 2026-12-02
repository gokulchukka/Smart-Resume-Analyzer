# ResumeIQ User Guide

## What ResumeIQ does

ResumeIQ reviews the readable text in a PDF or DOCX resume and returns a structured summary of sections, skills, writing-quality signals, and (when supplied) alignment with a job description. It gives suggestions for improving the resume; it does not verify claims or make a hiring decision.

## Analyze a resume

1. Start the backend and frontend using the project setup instructions in [Technical Documentation](technical-documentation.md#7-configuration-and-local-development).
2. Open `http://localhost:5173` and choose **Upload**.
3. Select a text-based `.pdf` or `.docx` file. The default upload size limit is 5 MB.
4. Optionally enter a target role and paste a job description. A job description enables job keyword and skills matching.
5. Submit the form and review the results page.

Password-protected PDFs and scanned image-only PDFs are not supported. Convert or OCR a scanned resume to a text-based PDF before analysis. The application reads DOCX paragraphs and tables; very complex layouts may affect reading order.

## Read the results

- **Overall score:** A weighted heuristic summary of the available measures.
- **Section completeness:** Detection of nine common resume sections.
- **Job Match and Skills Match:** Only calculated when a job description is provided. Without one, these are unavailable rather than zero.
- **Matched and missing terms:** Terms detected by the local skill catalogue and keyword analysis. A missing term may reflect wording or extraction limitations.
- **Strengths, weaknesses, recommendations, checklist:** Suggested edits tied to detected structure and content. Add only accurate, supportable information to a resume.
- **Quality indicators:** Approximate counts of words, bullets, action verbs, and quantified achievements.

See the scoring breakdown in [Technical Documentation](technical-documentation.md#5-scoring) to understand the weights.

## Dashboard and history

Dashboard shows aggregates over saved analyses, including total analyses, average and best overall scores, and frequently extracted skills. History lists saved analyses. Open an item to view its details. A saved item can be deleted; deletion also removes its linked recommendations.

## Download a report

Open a saved analysis and select the PDF report download action. The server generates the report from the stored structured analysis.

## Privacy and data handling

The uploaded file is held in a temporary directory while it is analyzed; the temporary upload is removed after the request. The raw resume text is not saved as a database field. SQLite does store the source filename, file metadata, extracted skills, scores, findings, and recommendations. Treat the database as containing potentially sensitive derived resume information and protect or remove it according to your needs.

## Troubleshooting

| Issue | What to check |
|---|---|
| Upload says file type is invalid | Use an actual PDF or DOCX file; changing the extension alone does not convert a file |
| File exceeds the limit | Reduce the file size or increase `MAX_UPLOAD_SIZE_MB` |
| No readable text found | Use a text-based PDF or DOCX; OCR scanned PDFs first |
| Frontend cannot reach API | Confirm Flask is running and check `VITE_API_BASE_URL` or Vite proxy configuration |
| Job match is unavailable | Provide a job description; resume-only mode omits those measures by design |
| A section or skill is missed | Try clear section headings and common terminology; detection is heuristic |
