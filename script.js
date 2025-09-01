/* eslint-env browser */

//Clocks update
function updateClock(cityId, dateId, timeZone) {
    let now = new Date();
    let optionsTime = {hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false, timeZone: timeZone};
    let optionsDate = { weekday: 'long', year: 'numeric', month:'long', day: 'numeric', timeZone: timeZone };
    
    document.getElementById(cityId).textContent = new Intl.DateTimeFormat('en-GB', optionsTime).format(now);
    document.getElementById(dateId).textContent = new Intl.DateTimeFormat('en-GB', optionsDate).format(now);
}

function refreshClocks() {
    updateClock('clock-nairobi', 'date-nairobi', 'Africa/Nairobi');
    updateClock('clock-london', 'date-london', 'Europe/London');
    updateClock('clock-ny', 'date-ny', 'America/New_York');
}
setInterval(refreshClocks, 1000);
refreshClocks();

//Auto add Date and Time
function updateClockForm() {
const now = new Date();

//Format time for Nairobi
const nairobiTime = new Date(now.toLocaleString("en-US", {timeZone: "Africa/Nairobi"}));

//Update clock display
const hours = String(nairobiTime.getHours()).padStart(2, '0');
const minutes = String(nairobiTime.getMinutes()).padStart(2, '0');
const seconds = String(nairobiTime.getSeconds()).padStart(2, '0');

const dateString = nairobiTime.toLocaleDateString('en-GB', {
  weekday: 'long',
  year: 'numeric',
  month: 'long',
  day: 'numeric'
});
document.getElementById('clock-nairobi').textContent = `${hours}:${minutes}:${seconds}`;
document.getElementById('date-nairobi').textContent = dateString;

//Autofill form inputs
document.getElementById('dateField').value = nairobiTime.toISOString().split('T')[0];
document.getElementById('timeField').value = `${hours}:${minutes}`;
}

setInterval(updateClockForm, 1000);
updateClockForm();

//Update currency combination
document.getElementById('pair').addEventListener('change', function () {
let [from, to] = this.value.split(' - ');
document.getElementById('from_currency').value = from;
document.getElementById('to_currency').value = to;
});

//Autofill immediately on page load for first option
document.getElementById('pair').dispatchEvent(new Event('change'));
