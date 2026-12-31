const { commands, window, workspace, Uri, Task, TaskScope, ProcessExecution, tasks } = require("vscode");
const { copyFile, mkdir, constants } = require("node:fs/promises");
const { homedir } = require("node:os");
const { join, dirname } = require("node:path");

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

async function runSage() {
  const doc = window.activeTextEditor?.document;
  if (doc?.languageId !== "sagemath" || doc.uri.scheme !== "file" || !(await doc.save())) return;
  const bin = join(homedir(), ".local/share/proof-friends/sage/bin");
  const run = new ProcessExecution(join(bin, "sage"), ["-c", `load(${JSON.stringify(doc.fileName)})`], {
    cwd: dirname(doc.fileName),
    env: { PATH: bin + ":" + process.env.PATH },
  });
  await tasks.executeTask(new Task({ type: "process" }, TaskScope.Workspace, "Run SageMath File", "ProofFriends", run, []));
}

exports.activate = async ({ subscriptions, globalState }) => {
  const open = () => commands.executeCommand("workbench.action.openWalkthrough", "prooffriends.guide#welcome");
  subscriptions.push(commands.registerCommand("prooffriends.welcome", open));
  subscriptions.push(commands.registerCommand("prooffriends.runSage", runSage));
  for (const name of ["Double.lean", "Double.thy", "Double.v", "DoubleScript.sml", "Identity.agda", "Groups.jl", "Rings.sage"]) {
    subscriptions.push(commands.registerCommand("prooffriends." + name, () => example(name)));
  }
  if (globalState.get("visited")) return;
  await globalState.update("visited", true);
  if (!window.tabGroups.activeTabGroup.activeTab) await open();
};
