const { commands, window, workspace, Uri } = require("vscode");
const { copyFile, mkdir, constants } = require("node:fs/promises");
const { join } = require("node:path");

async function example(name) {
  const folder = join(workspace.workspaceFolders[0].uri.fsPath, "examples");
  const file = join(folder, name);
  await mkdir(folder, { recursive: true });
  try {
    await copyFile(join(__dirname, name), file, constants.COPYFILE_EXCL);
  } catch (error) {
    if (error.code !== "EEXIST") throw error;
  }
  await window.showTextDocument(Uri.file(file), { preview: false });
}

exports.activate = async ({ subscriptions, globalState }) => {
  const open = () => commands.executeCommand("workbench.action.openWalkthrough", "prooffriends.guide#welcome");
  subscriptions.push(commands.registerCommand("prooffriends.welcome", open));
  for (const name of ["Double.lean", "Double.thy", "Double.v", "DoubleScript.sml", "Identity.agda"]) {
    subscriptions.push(commands.registerCommand("prooffriends." + name, () => example(name)));
  }
  if (globalState.get("visited")) return;
  await globalState.update("visited", true);
  if (!window.tabGroups.activeTabGroup.activeTab) await open();
};
