'use strict';
(() => {
  const G = window.GUIDE, X = window.EXAM, id = (s, g) => `t${s}-${g}`;
  const topics = G.topics || X.sections.map((s, i) => ({ name: s.mn, items: s.groups.map((g, j) => ({ ...G.types[i][j], title: g.type, sub: `${s.mn}, ${j + 1}-р хэсэг: ${g.q.length} асуулт`, link: `${i}-${j}` })) }));
  const spare = G.minutes ? [] : X.sections.slice(0, 2).map((s, i) => s.minutes - G.types[i].reduce((n, t) => n + t.min, 0));
  const about = G.about ? G.about.map(p => `<p>${p}</p>`).join('') : '<p>NAT-TEST нь JLPT-ийн бүтцийг дагадаг тул нэг бэлтгэл хоёуланд нь тустай. Доорх тоо NAT-TEST-ийн 2026 оны 11-р сарын албан ёсны тайлангаас.</p>';
  const ul = a => `<ul>${a.map(x => `<li>${x}</li>`).join('')}</ul>`;
  const table = (head, rows) => `<div class="scroll"><table><thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  document.getElementById('app').innerHTML = `<div class="wide guide"><nav class="side" aria-label="Агуулга">
    <h2>Ерөнхий</h2><a href="#start">Шалгалтын бүтэц</a>${G.forms ? `<a href="#forms">${G.formsTitle || 'Монгол дагавартай тулгах'}</a>` : ''}
    ${topics.map((s, i) => `<h2>${s.name}</h2>${s.items.map((t, j) => `<a href="#${id(i, j)}">${t.title}</a>`).join('')}`).join('')}
    <h2>Бэлтгэл</h2><a href="#plan">4 долоо хоногийн төлөвлөгөө</a><a href="#day">Шалгалтын өдөр</a></nav>
    <div class="sheet"><section id="start"><h1>${X.name || X.level} шалгалтын заавар</h1>
      ${about}${table(G.tableHead || ['Түвшин', 'Хугацаа (мин)', 'Асуулт', 'Тэнцэх / 180'], G.levels)}
      ${G.minutes ? `<p>${G.minutes}</p>` : `<p>N5, N4: үгийн сан + дүрэм, уншлага + сонсгол. Хэл, уншлагаас 120-оос 38, сонсголоос 60-аас 19 оноо заавал авна. N3-аас дээш гурван хэсэг тус бүрээс 60-аас 19.</p>
      <p>Доорх заавар ${X.level} / ${X.nat}-д зориулсан. Минутууд нь бидний санал бөгөөд албан ёсных биш. Үгийн сан, дүрмийн хэсэгт хариултаа шалгах ${spare.join(', ')} минут үлдэнэ.</p>`}</section>
    ${G.forms ? `<section id="forms"><h2>${G.formsTitle || 'Монгол дагавартай тулгах'}</h2><p>${G.formsIntro}</p>${table(G.formsHead || ['Япон', 'Яаж бүтдэг', 'Монгол'], G.forms)}</section>` : ''}
    ${topics.map((s, i) => s.items.map((t, j) => `<section id="${id(i, j)}">
      <p class="soft">${t.sub}${t.min ? `, ойролцоогоор ${t.min} минут` : ''}</p><h2>${t.title}</h2><p>${t.see}</p>
      <h3>Яаж бодох вэ</h3><ol>${t.steps.map(x => `<li>${x}</li>`).join('')}</ol>
      <p><b>Гол урхи:</b> ${t.trap}</p><p><b>Яаж бэлдэх вэ:</b> ${t.learn}</p>
      ${t.link || t.href ? `<p><a href="${t.href || `index.html?level=${window.LEVEL}#practice-${t.link}`}">Энэ төрлийг дасгалжуулах</a></p>` : ''}</section>`).join('')).join('')}
    <section id="plan"><h2>4 долоо хоногийн төлөвлөгөө</h2><p>${G.who}</p>${table(['Хэзээ', 'Юу хийх'], G.plan)}</section>
    <section id="day"><h2>Шалгалтын өдөр</h2>${ul(G.day)}</section>
    <p class="soft" style="margin-top:32px">Ноорог: хянагч шалгаагүй.</p></div></div>`;
  if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
})();
