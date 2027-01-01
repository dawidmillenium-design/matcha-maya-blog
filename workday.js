'use strict';
const form = document.querySelector('#workday');
const field = name => form.elements.namedItem(name);
const zone = form.dataset.zone;
const local = new Intl.DateTimeFormat('en-GB', {
  timeZone: zone, weekday:'short', day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'
});
field('day').value = new Date().toISOString().slice(0,10);
function update() {
  const date = new Date(field('day').value + 'T' + field('hour').value + 'Z');
  document.querySelector('#call').textContent = Number.isFinite(date.getTime())
    ? local.format(date) + ' in ' + form.dataset.city
    : 'Choose a UTC date and time.';
  const [days, minutes, fare, pass] = ['days','minutes','fare','pass'].map(key => field(key).valueAsNumber);
  const result = document.querySelector('#cost');
  if (![days,minutes,fare,pass].every(Number.isFinite) || !form.checkValidity()) {
    result.textContent = 'Enter workdays, travel time, return fare and desk price. Use zero for free items.';
    return;
  }
  const total = days * (pass + fare);
  const hours = days * minutes * 2 / 60;
  result.textContent = 'Desk and travel total ' + total.toFixed(2) + ' in your chosen currency. Travel time ' +
    hours.toFixed(1) + ' hours. A walkable desk with no fare breaks even at ' + (pass + fare).toFixed(2) + ' per day.';
}
form.addEventListener('input',update);
form.addEventListener('submit',event => event.preventDefault());
update();
