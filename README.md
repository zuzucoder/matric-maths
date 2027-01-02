# StudyBase · Grade 12 Study Space

A sage-themed, interactive practice site for Grade 12 NSC Maths, Physical Sciences and Life Sciences. The home page lets students choose a subject, browse topics and open question-by-question practice with matching memo reveals.

## Run locally

Open `index.html` in a browser, or serve this folder over HTTP for consistent local file loading:

```powershell
py -m http.server 8000
```

Then visit `http://localhost:8000`. Keep the folder structure intact.

## Practice sets

The topic directory contains 55 topic sets: 10 Maths, 20 Physical Sciences and 25 Life Sciences. Generated assets currently include 361 Maths question/memo pairs, 703 Physical Sciences pairs and 981 Life Sciences pairs. `annuities.html` contains an additional verified Annuities set with 18 question crops and 40 memo continuation pages; it is linked from Maths Paper 1.

The two Number Patterns questions without matching memo sections are left out rather than paired speculatively; memo-only sections with no supplied question image are also omitted. The supplied Definitions PDF is used for both question and memo extraction, with page headings used to separate the two.

Source PDFs remain in their original folders (the Definitions PDF is copied under `sources/`). Recolored and cropped practice images are written under `assets/topic-practice/` so source files stay untouched.

## StudyBase accounts

All four pages use Supabase Auth through the pinned browser SDK in vendor/.
Enable email sign-ups and email confirmation. In Supabase Authentication
→ URL Configuration, set the Site URL to https://studybase.co.za/ and
allow that address for confirmation and password reset redirects.
Configure custom SMTP for delivery to students outside the project team.
Use only the publishable key in this static site.

The account button opens sign-in, registration, password recovery and
sign-out for the current browser. Practice remains public. Saved questions
and progress use the existing browser storage and are shared across accounts
on the same browser. Signing out does not erase them.
