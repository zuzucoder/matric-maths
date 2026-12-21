# StudyBase design system

## Product and reference

StudyBase is a Grade 12 South African exam practice site. The supplied StudyClix screenshots are a structural reference for browsing subjects, papers, topics, question crops, and matching memo reveals. Keep StudyBase's own name, sage palette, content, and page structure.

## Design principles

- Make the study task the main focus: choose a subject, choose a topic, attempt a question, then reveal its memo.
- Organize Life Sciences first by Paper 1 or Paper 2, then by the relevant study units. The scientific method is shared across both papers.
- Keep the experience calm, clear, and editorial. Use direct language, clear type hierarchy, and consistent spacing.
- Do not add decorative illustrations, floating shapes, glow effects, decorative gradients, or generic stock imagery.
- Every graphic must communicate a subject, brand, or action. The StudyBase graduation cap and book logo, subject symbols, exam crops, memo crops, bookmark, print, and reveal icons have specific purposes.
- Keep colors restrained: warm paper, sage and forest green, quiet teal, and limited ochre accents. Use color for hierarchy and interaction states.
- Keep component geometry consistent: 10–14px radii, one-pixel borders, restrained shadows, and shared spacing steps.
- Use Manrope throughout the interface for headings, topic names, body copy, controls, and brand lettering. Build hierarchy with size and weight while keeping the type family consistent.
- Avoid oversized uppercase eyebrows, duplicate explanations, arbitrary numeric badges, decorative pills, and status labels that do not help a student act.
- Make hover, focus, completed, bookmarked, and memo-expanded states clear and consistent. Support keyboard focus and reduced motion.
- Preserve responsive behavior, accessible labels, and print layouts. Keep long question and memo continuation pages intact.
- Use staged focus: present one useful next action at a time, and keep the memo reveal inside its question card. Subject and paper choices stay grouped to reduce decision load (Hick's law).
- Confirm completion immediately with a brief pulse. Keep state feedback within the Doherty threshold: respond instantly, and keep motion short, normally below 400 ms.
- Apply Fitts's law to touch controls: interactive targets are at least 44 × 44 px, with clear spacing and generous click areas.
- Use quick icon crossfades with a slight blur on state changes, and reveal memo content with a clipped mask while the same question card expands.
- Use a restrained elastic overshoot on hover and press states so elements can pass the resting position slightly, then settle. Keep movement purposeful and subtle.
- Trim blank outer scan margins without cutting printed content or memo end markers. Printing waits for question and memo images to decode, prints the full study set, and allows long cards to flow across paper pages without forcing large blank gaps.

## Tokens

- Canvas: `#F5F5F0`
- Paper: `#FFFFFF`
- Panel: `#EAF0E8`
- Border: `#D6DED4`
- Text: `#26332B`
- Muted text: `#627166`
- Sage: `#47664B`
- Deep sage: `#304B37`
- Teal: `#3F7374`
- Ochre: `#A86F3E`
