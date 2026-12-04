I checked kk.json, ru.json and uz.json against en.json line by line. All three have exactly the same keys as en.json, nothing missing and nothing extra. I skipped the `TODO(owner)` strings and the non-text fields (`type`, `page`, `href`). In Uzbek, ‘ is used correctly in every o‘/g‘ (83 times) and ’ in every tutuq belgisi (32 times). No ASCII ' or ʻ/ʼ characters were found. I did not change any files.

---

## Kazakh (kk.json)

1. **ui.theme_toggle**: "Жарық және қараңғы тақырыпты ауыстыру". Unnatural/literal: "Жарық" means "light" as in brightness, not a theme colour. Also, the wording says you swap the themes themselves, not switch between them. → "Ашық және қараңғы тақырып арасында ауысу"
2. **ui.theme_light**: "Жарық". Unnatural (the standard UI word is "Ашық"). → "Ашық"
3. **ui.footer_note**: "AI көмегімен жасалып, автор тексерген. …". Grammar: the first verb is passive and the second is active, so the two halves don't agree. "AI" is also not native here. → "ЖИ көмегімен жасалып, автор тарапынан тексерілген. Cookie файлдары мен бақылау жоқ."
4. **"AI" across the site** (ui.footer_note; pages.learning.sections[0].items[2].title/text; pages.projects.sections[0].items[3].text): "AI негізіндегі…", "AI кодтау көмекшілерін…", "AI көмекшісімен…". Terminology: Kazakh uses "жасанды интеллект" or "ЖИ", and the ru/uz files already use their native terms (ИИ, sun’iy intellekt). → "ЖИ негізіндегі бағдарламалық инженерия", "ЖИ кодтау көмекшілерін…", "ЖИ көмекшісімен…"
5. **ui.footer_privacy / pages.contact.sections[2].heading**: "Құпиялылық туралы мәлімдеме". Unnatural for UI. → "Құпиялылық саясаты". Change pages.contact.description to match: "…осы сайттың құпиялылық саясаты".
6. **pages.index.sections[0].heading**: "Қысқаша". Unnatural: on its own it is an adverb ("briefly"). → "Қысқаша мәлімет"
7. **pages.index.sections[1].items[0].link.label**: "Білімім туралы оқу". Literal: "оқу" can mean both "read" and "study", so it is ambiguous. → "Білімім туралы толығырақ"
8. **pages.index.sections[1].items[1].text**: "Оқыған пәндерім және олардан не үйрендім." Grammar: a noun phrase is joined to a finite clause. → "Оқыған пәндерім және олардан не үйренгенім."
9. **pages.index.sections[1].items[3].text**: "Телефон нөмірінсіз маған хат жазыңыз." Wrong meaning: it reads as "write to me without (including) a phone number". → "Маған жазыңыз — телефон нөмірі қажет емес."
10. **pages.education.sections[0].items[0].meta**: "2024 – қазір". Unnatural. → "2024 – қазірге дейін · Алматы, Қазақстан"
11. **pages.education.sections[0].items[0].text**: "(бітіру жылы: 2028)". Wrong meaning: the English says "expected". → "(болжамды бітіру жылы: 2028)"
12. **pages.education.sections[1].text**: "…технологияның түйіскен жерінде тұр. … деректер базасы мен бағдарламаны жобалағанды…". Literal ("тұр"), and the software term doesn't match the one used on the Learning page ("бағдарламалық жасақтама"). → "Ақпараттық жүйелер — бизнес пен технологияның тоғысындағы сала. … содан кейін оны қолдайтын деректер базасы мен бағдарламалық жасақтаманы жобалағанды ұнатамын."
13. **The word for "app" is not consistent**: "қолданба" in ui.form.hint/success and the privacy text, but "қосымша" in pages.learning.sections[0].items[1].text ("веб-қосымша"), pages.activities.sections[0].items[0].text ("мобильді қосымшалар") and pages.projects.sections[0].items[2].text ("веб-қосымшасы"). → use "қолданба" everywhere: "веб-қолданба", "мобильді қолданбалар", "веб-қолданбасы"
14. **pages.activities.sections[0].heading**: "Сабақтан тыс іс-әрекеттер". The same wording is in pages.activities.description ("сабақтан тыс іс-әрекеттері"). Unnatural: "іс-әрекет" means behaviour or a deed. → "Сабақтан тыс қызмет" / "…сабақтан тыс қызметі". Optional: to match ru "Деятельность" and uz "Faoliyat", change ui.nav.activities from "Белсенділік" (which means "activeness") to "Қызмет", and pages.activities.title/heading to "Қызмет және жетістіктер".
15. **pages.activities.sections[0].items[1].text**: "…онлайн оқу платформасын бастадым…". Literal (calque of "I started"). → "…BilimBase онлайн оқу платформасын іске қостым және оның әзірленуі мен релиздерін үйлестіремін."
16. **pages.activities.sections[1].items[0].text**: "Мәртебесі: процесте." A Russism (a word borrowed from Russian where Kazakh has its own). → "Мәртебесі: дайындалуда."
17. **pages.projects.sections[0].items[1].meta**: "5 адамдық команда". Wrong word: "адамдық" means "humanity/humaneness". → "5 адамнан тұратын команда"
18. **pages.projects.sections[0].items[0].tags[2]**: "Деплой". Russian jargon that also doesn't match the main text, which says "орналастырамын". → "Орналастыру"
19. **Course names left in English in the project meta**: pages.projects.sections[0].items[2].meta "Web Programming, 2026" and items[3].meta "Software Engineering TSIS #01". This is inconsistent with the translated course cards on the Learning page. → "Веб-бағдарламалау, 2026"; "Бағдарламалық инженерия, TSIS #01, 2026". Leaving "Engineering Lab" as is works, because the card shows it in brackets.
20. **pages.plans.sections[0].items[2].meta**: "Үздіксіз". Unnatural: it means "uninterrupted". → "Жалғасуда"
21. **pages.plans.lead**: "Келесі қадамдарым." This is the same as the section heading "Келесі қадамдар" directly below it, and it doesn't carry the meaning of "where I want to go". → "Алдағы мақсаттарым."

**Rating: 3.5/5.** The translation is accurate overall and key terms are consistent ("Ақпараттық жүйелер", "Оқу портфолиосы", "Жобалар", the official name ҚБТУ). But there are many calques and Russisms ("процесте", "Деплой", "AI", "Жарық" for the theme), one clear wrong word ("адамдық"), one grammar mismatch in the footer, and the word for "app" switches between two terms.

---

## Russian (ru.json)

1. **ui.theme_toggle**: "Переключить светлую и тёмную тему". Literal, and the grammar is wrong: you cannot "switch" both themes at once. → "Переключить тему: светлая / тёмная" (or "Переключение между светлой и тёмной темой")
2. **ui.footer_privacy / pages.contact.sections[2].heading**: "Заявление о конфиденциальности". Unnatural for a website. → "Политика конфиденциальности". In pages.contact.description: "…а также политика конфиденциальности этого сайта."
3. **pages.index.sections[1].items[1].text**: "Предметы, которые я изучал, и чему я на них научился." Unnatural ("на них"). → "Предметы, которые я изучал, и чему я на них научился" → "Изученные предметы и то, чему я на них научился" is still weak; use "Предметы, которые я изучал, и что они мне дали."
4. **pages.index.sections[1].items[3].text**: "Напишите мне без номера телефона." Wrong meaning: it sounds like an instruction to leave out a phone number. → "Напишите мне — номер телефона не нужен."
5. **pages.education.description**: "…и предыдущая школа." Unnatural. → "…бакалавриат по специальности «Информационные системы» в КБТУ и школьное образование."
6. **pages.education.sections[0].items[0].text**: "(год выпуска: 2028)". Wrong meaning: "expected" is missing. → "(ожидаемый год выпуска: 2028)"
7. **pages.learning.lead**: "…и то, что я практиковал на каждом из них." Literal (calque of "practised"). → "Избранные предметы программы «Информационные системы» и то, что я отработал на практике в каждом из них."
8. **pages.learning.sections[1].heading**: "Завершённые предметы". Unnatural. → "Пройденные предметы". Tags items[0–2].tags[0] "Завершено" → "Пройден"
9. **pages.activities.sections[0].items[1].text**: "…онлайн-платформу для обучения студентов, преподавателей и менеджеров…". Wrong meaning: it says the platform teaches teachers and managers, when they are its users. → "Я запустил BilimBase — онлайн-платформу для обучения, которой пользуются студенты, преподаватели и менеджеры, — и координирую её разработку и релизы."
10. **pages.projects.lead**: "В каждой карточке указана моя собственная роль. Командная работа принадлежит всей команде." Literal: "собственная" is redundant, and "work belongs to the team" is a calque of "credited to". → "В каждой карточке указана моя личная роль. Результат командной работы — заслуга всей команды."
11. **Course names left in English**: pages.projects.sections[0].items[2].meta "Web Programming, 2026" and items[3].meta "Software Engineering TSIS #01, 2026". Inconsistent with the Learning page. → "Веб-программирование, 2026"; "Программная инженерия, TSIS #01, 2026"
12. **pages.plans.sections[0].items[3].text**: "…степень бакалавра по информационным системам…". The programme name should keep its quotes and capital letter, as on every other page. → "Получить степень бакалавра по специальности «Информационные системы» с сильным портфолио реально запущенных проектов."
13. **pages.plans.lead**: "Мои следующие шаги." Same as the heading "Следующие шаги" directly below it. → "Куда я хочу двигаться дальше."
14. **pages.contact.sections[2].text**: "…в вашем собственном почтовом приложении…". Literal (calque of "your own"). → "…в вашем почтовом приложении…"

**Rating: 4.5/5.** The grammar is good, the masculine verb forms are consistent, and the terminology matches the official name (КБТУ, «Информационные системы», «Учебное портфолио», «Проекты»). The main problems are a few English calques and one real meaning error (item 9).

---

## Uzbek (uz.json)

1. **ui.theme_toggle**: "Yorug‘ va qorong‘i mavzuni almashtirish". Literal: it reads as replacing the themes, not switching between them. → "Yorug‘ va qorong‘i mavzu o‘rtasida almashish"
2. **ui.external_link_note**: "yangi oynada ochiladi". Wrong meaning: "oyna" is a window, not a tab. → "yangi varaqda ochiladi"
3. **ui.last_updated**: "So‘nggi yangilanish: 2026-yil dekabr". Grammar: the izofa suffix is missing. The same file already uses it correctly in "2026-yil kuzi" and "2027-yil bahori". → "So‘nggi yangilanish: 2026-yil dekabri"
4. **ui.footer_privacy / pages.contact.sections[2].heading**: "Maxfiylik bayonoti". Unnatural for UI. → "Maxfiylik siyosati". In pages.contact.description: "…ushbu saytning maxfiylik siyosati."
5. **pages.index.sections[0].items[2].title**: "Asosiy yo‘nalishlar". Terminology clash: the line just above uses "Yo‘nalish" to mean "Major". → "Asosiy qiziqish sohalari"
6. **pages.index.sections[1].items[0].link.label**: "Ta’limim haqida o‘qish". Literal. → "Ta’limim haqida batafsil"
7. **pages.index.sections[1].items[3].text**: "Telefon raqamisiz menga yozing." Wrong meaning: it reads as "write without a phone number". → "Menga yozing — telefon raqami shart emas."
8. **pages.education.sections[0].items[0].text**: "(bitirish yili: 2028)". Wrong meaning: "expected" is missing. → "(taxminiy bitirish yili: 2028)"
9. **pages.education.sections[1].text**: "Axborot tizimlari biznes va texnologiya tutashgan joyda turadi." Literal. → "Axborot tizimlari biznes va texnologiyalar tutashuvida joylashgan soha."
10. **pages.learning.sections[1].heading**: "Tugatilgan fanlar", with tags "Tugatilgan". Unnatural: it sounds like the subjects were "terminated". It also doesn't match "O‘qiyapman" in style. → "Yakunlangan fanlar"; tags → "Yakunlangan"
11. **pages.activities.sections[0].items[1].title / text**: "BilimBase loyihasini boshlash" / "…platformasini boshladim…". Literal (calque of "start"). → "BilimBase’ga asos solish" / "…BilimBase onlayn ta’lim platformasiga asos soldim va uning ishlab chiqilishi hamda relizlarini muvofiqlashtiraman."
12. **pages.projects.lead**: "Jamoaviy ish butun jamoaga tegishli." Literal (calque of "credited to"). → "Jamoaviy ish natijasi — butun jamoaning xizmati."
13. **pages.projects.sections[0].items[0].text**: "…relizlarni prodakshn-serverga o‘zim joylashtiraman." The transliteration is unnatural. → "…relizlarni ishchi (production) serverga o‘zim joylashtiraman."
14. **pages.projects.sections[0].items[0].tags[2]**: "Deploy". Left in English, and it doesn't match "joylashtiraman" in the text. → "Joylashtirish"
15. **pages.projects.sections[0].items[1].tags[2]**: "Admin panel". Grammar: the izofa suffix is missing. → "Admin paneli"
16. **Course names left in English**: pages.projects.sections[0].items[2].meta "Web Programming, 2026" and items[3].meta "Software Engineering TSIS #01, 2026". Inconsistent with the Learning page. → "Veb-dasturlash, 2026"; "Dasturiy injiniring, TSIS #01, 2026"
17. **pages.plans.lead**: "Keyingi qadamlarim." Same as the heading "Keyingi qadamlar" directly below it. → "Keyingi maqsadlarim."
18. **pages.plans.sections[0].items[1].text**: "…krossplatforma mobil dasturlashni…". Grammar: an adjective form is needed. → "…krossplatformali mobil dasturlashni…"
19. **pages.plans.sections[0].items[2].meta**: "Doimiy". Unnatural as a status label. → "Davom etmoqda"
20. **pages.contact.sections[2].text**: "Men faqat bo‘lishishga tayyor bo‘lgan ma’lumotlarni…". Unnatural/colloquial word for "share". → "Men faqat baham ko‘rishga tayyor bo‘lgan ma’lumotlarni…"

**Rating: 4/5.** The alphabet and apostrophes are correct throughout, and key terms are consistent ("Axborot tizimlari", "O‘quv portfoliosi", "Loyihalar", "Qozog‘iston-Britaniya texnika universiteti"). The problems are a few literal calques, two missing izofa suffixes, one tab/window mistake, and "yo‘nalish" being used for two different things on the same page.

---

**Problems shared by all three languages**, each worth one fix per file:
- The "without a phone number" card text reads as an instruction rather than a reassurance.
- "Expected" is missing from the graduation year.
- Course names in the project meta are left in English.
- "Privacy statement" should use the native word for "policy".
- The Plans page intro repeats the heading directly below it.
