// Google Apps Script that writes Fort Duel results to a Google Sheet.
// 1. Make a new Google Sheet. Open Extensions, then Apps Script. Paste this file.
// 2. Select Deploy, New deployment, Web app. Execute as: Me. Who has access: Anyone.
// 3. Copy the web app address into RESULTS_URL in index.html.
function doPost(e) {
  const line = String(e.postData.contents).slice(0, 1000);
  if (/^[a-z0-9]{1,8}\|[A-Za-z0-9|.\/-]+$/.test(line)) {
    const cells = line.split('|').map(x => "'" + x);
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    SpreadsheetApp.getActiveSpreadsheet().getSheets()[0].appendRow([new Date()].concat(cells));
    lock.releaseLock();
  }
  return ContentService.createTextOutput('ok');
}
