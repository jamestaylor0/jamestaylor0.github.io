// Site settings shared by every page: title, menu, footer, LaTeX macros.
window.SITE = {
  title: "Semilinear Character Tables",
  footer: "© James Taylor",

  // The menu: [label, file]. Add a line here when you add a page.
  nav: [
    ["Home", "index.html"],
    ["Basic Theory", "basic-theory.html"],
    ["Small Groups", "groupsofsmallorder.html"],
    ["Families", "families.html"],
    ["References", "references.html"],
  ],

  // Your own LaTeX commands, usable on every page.
  // Write each backslash twice here.
  macros: {
    "\\arraystretch": "1.3",          // row spacing in arrays (character tables)
    "\\bQ": "\\mathbb{Q}",
    "\\Z": "\\mathbb{Z}",
    "\\R": "\\mathbb{R}",
    "\\C": "\\mathbb{C}",
    "\\Aut": "\\mathrm{Aut}",
    "\\ind": "\\mathrm{ind}",
    "\\GL": "\\mathrm{GL}",
    "\\Br": "\\mathrm{Br}",
    "\\F": "\\mathbb{F}",
    "\\fT": "\\mathfrak{T}",
    "\\Irr": "\\operatorname{Irr}",
    "\\Gal": "\\operatorname{Gal}",
        // Orbits of characters. On the FIRST row of an orbit, end the row with
    //   & \orbit{number of rows in the orbit}{first number}{second number}
    // and leave the last three columns of the orbit's other rows empty.
       "\\orbit": function (ctx) {
      var k = parseInt(ctx.consumeArgs(1)[0].map(function (t) { return t.text; }).reverse().join(""), 10) || 1;
      if (k < 2) return "& #1 & #2";
      var stretch = parseFloat((window.SITE.macros || {})["\\arraystretch"]) || 1;
      var skip = 1.2 * stretch;                       // height of one table row, in em
      var gap = 0.5;                                  // how much shorter than its rows the brace is, in em
      var h = k * skip - gap;
      var drop = "\\smash{\\raisebox{-" + ((k - 1) * skip / 2).toFixed(3) + "em}{$";
      return drop + "\\textcolor{ff7a1a}{\\left.\\rule[" + (0.25 - h / 2).toFixed(3) + "em]{0em}{" + h.toFixed(3) +
        "em}\\right\\}}$}} & " + drop + "#1$}} & " + drop + "#2$}}";
    },
    // Same as \\orbit, but with only one number: \\orbitone{rows}{number}
    "\\orbitone": function (ctx) {
      var k = parseInt(ctx.consumeArgs(1)[0].map(function (t) { return t.text; }).reverse().join(""), 10) || 1;
      if (k < 2) return "& #1";
      var stretch = parseFloat((window.SITE.macros || {})["\\arraystretch"]) || 1;
      var skip = 1.2 * stretch;                       // height of one table row, in em
      var gap = 0.5;                                  // how much shorter than its rows the brace is, in em
      var h = k * skip - gap;
      var drop = "\\smash{\\raisebox{-" + ((k - 1) * skip / 2).toFixed(3) + "em}{$";
      return drop + "\\textcolor{ff7a1a}{\\left.\\rule[" + (0.25 - h / 2).toFixed(3) + "em]{0em}{" + h.toFixed(3) +
        "em}\\right\\}}$}} & " + drop + "#1$}}";
    },
  },
};
