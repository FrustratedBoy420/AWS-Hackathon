// The only inputs are JSON data and the two bundled ornaments.
#let card = json(bytes(sys.inputs.recipe))
#let t = card.terms
#let teal = rgb("#0e4643")
#let rust = rgb("#98371c")
#let ink = rgb("#253633")
#let brass = rgb("#b68c4c")
#let hairline = 0.55pt + rgb("#d5c5a8")
#let is-rtl = card.lang == "ur"
#let body = ("Source Sans 3", "Noto Sans Devanagari", "Noto Naskh Arabic")
#let display = ("Cormorant Garamond",) + body
#let flower = image(bytes(sys.inputs.flower), height: 9mm, alt: none)
#let vine = image(bytes(sys.inputs.vine), width: 28mm, alt: none)
#set document(title: card.title, author: "Miraaz")
#set text(font: body, size: if is-rtl { 14pt } else { 12pt }, fill: ink,
  lang: card.lang, dir: if is-rtl { rtl } else { ltr })
#set par(leading: 0.76em, justify: false)
#set page(
  paper: "a4", margin: (x: 19mm, top: 31mm, bottom: 23mm),
  header-ascent: 5mm, footer-descent: 4mm,
  header: [
    #grid(columns: (auto, 1fr), align: horizon,
      grid(columns: (auto, auto), column-gutter: 3mm, align: horizon, flower,
        text(font: display, size: 22pt, fill: teal, dir: ltr)[Miraaz]),
      align(end, text(fill: rust, size: 11pt)[#t.recipes #h(2mm) · #h(2mm) #t.steps #card.steps.len()]))
    #v(1mm)
    #line(length: 100%, stroke: .85pt + brass)
  ],
  footer: context [
    #line(length: 100%, stroke: hairline)
    #v(1mm)
    #grid(columns: (1fr, auto, 1fr), align: horizon,
      align(start, text(fill: teal, size: 10pt)[Miraaz]), vine,
      align(if is-rtl { left } else { right }, text(dir: ltr, size: 10pt)[#counter(page).display("1 / 1", both: true)]))
  ]
)
#show heading: it => block(sticky: true, above: 7mm, below: 4mm,
  text(font: display, size: 22pt, fill: teal, weight: 600, it.body))
#if card.photo != "" {
  image(card.photo, width: 100%, height: 53mm, fit: "cover", alt: card.title)
  v(1mm)
}
#heading(level: 1, text(size: 33pt, card.title))
#if card.sample { block(text(fill: rust)[#t.replay]) }
#if card.incomplete {
  block(width: 100%, fill: rgb("#fff2dd"), inset: 9pt, stroke: (left: 2pt + rust))[
    #text(fill: rust)[#t.incomplete · #t.checkPdf]
  ]
}
#let ingredients = card.steps.filter(s => s.item != "")
#if ingredients.len() > 0 {
  heading(level: 2, t.ingredients)
  for s in ingredients {
    block(width: 100%, above: 0pt, below: 0pt, inset: (y: 9pt), stroke: (bottom: hairline))[
      #grid(columns: (1fr, 1fr, auto), column-gutter: 4mm, align: horizon,
        text(fill: teal, s.item), align(end, s.amount),
        text(size: 10pt, fill: rust)[#t.step #s.num])
    ]
  }
}
#heading(level: 2, t.method)
#if card.steps.len() == 0 { t.noMethodPdf }
#for s in card.steps {
  block(width: 100%, above: 8pt, below: 8pt, inset: (y: 4pt),
        breakable: s.cue.len() > 600)[
    #if s.cue != "" {
      block(width: 100%, inset: 10pt, fill: rgb("#f7f1e4"), below: 8pt)[
        #text(fill: rust, size: 11pt)[#t.cue]
        #linebreak()
        #text(fill: teal, s.cue)
      ]
    }
    #grid(columns: (11mm, 1fr, auto), align: horizon, column-gutter: 2mm,
      text(font: display, size: 17pt, fill: rust, s.num),
      [#text(fill: teal, s.method) #if s.item != "" [ · #s.amount]],
      text(size: 10pt, fill: rust, s.phase))
  ]
}
