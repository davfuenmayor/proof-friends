const { commands, window, workspace, Uri, Task, TaskScope, ProcessExecution, tasks, TaskRevealKind, TaskPanelKind, StatusBarAlignment } = require("vscode");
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
  if (name.endsWith(".ipynb")) {
    await window.showNotebookDocument(await workspace.openNotebookDocument(Uri.file(file)), { preview: false });
  } else {
    await window.showTextDocument(Uri.file(file), { preview: false });
  }
}

async function runSage() {
  const doc = window.activeTextEditor?.document;
  if (doc?.languageId !== "sagemath" || doc.uri.scheme !== "file" || !(await doc.save())) return;
  const bin = join(homedir(), ".local/share/proof-friends/sage/bin");
  const run = new ProcessExecution(join(bin, "sage"), ["-c", `load(${JSON.stringify(doc.fileName)})`], {
    cwd: dirname(doc.fileName),
    env: { PATH: bin + ":" + process.env.PATH },
  });
  const task = new Task({ type: "process" }, TaskScope.Workspace, "Run SageMath File", "ProofFriends", run, []);
  task.presentationOptions = { reveal: TaskRevealKind.Always, panel: TaskPanelKind.Dedicated, focus: false, clear: true };
  await tasks.executeTask(task);
}

function guidePanels(subscriptions) {
  const action = window.createStatusBarItem(StatusBarAlignment.Left, 100);
  const opened = new WeakSet();
  function show(editor) {
    action.hide();
    const doc = editor?.document;
    if (doc?.uri.scheme !== "file") return;
    if (doc.languageId === "isabelle") {
      action.text = "$(preview) Isabelle Infoview";
      action.tooltip = "Show goals and messages for the command at the cursor";
      action.command = "isabelle.infoview";
      // Respect a closed panel when returning to the same theory.
      if (!opened.has(doc)) {
        opened.add(doc);
        commands.executeCommand("isabelle-infoview.focus", { preserveFocus: true })
          .then(undefined, () => opened.delete(doc));
      }
    } else if (doc.languageId === "sagemath") {
      action.text = "$(play) Run SageMath in Terminal";
      action.tooltip = "Run this file (F5). Use print(...) to display results.";
      action.command = "prooffriends.runSage";
    } else return;
    action.show();
  }
  subscriptions.push(action, window.onDidChangeActiveTextEditor(show));
  show(window.activeTextEditor);
}

exports.activate = async ({ subscriptions, globalState }) => {
  const open = () => commands.executeCommand("workbench.action.openWalkthrough", "prooffriends.guide#welcome");
  subscriptions.push(commands.registerCommand("prooffriends.welcome", open));
  const welcome = window.createStatusBarItem(StatusBarAlignment.Right, 10);
  welcome.text = "$(book) ProofFriends";
  welcome.tooltip = "Open the ProofFriends welcome guide";
  welcome.command = "prooffriends.welcome";
  welcome.show();
  subscriptions.push(welcome);
  subscriptions.push(commands.registerCommand("prooffriends.runSage", runSage));
  for (const name of ["Diagonal.lean", "FixedPoint.thy", "Trees.v", "ClassesScript.sml", "ExcludedMiddle.agda", "Groups.jl", "Fibonacci.ipynb"]) {
    subscriptions.push(commands.registerCommand("prooffriends." + name, () => example(name)));
  }
  guidePanels(subscriptions);
  if (globalState.get("visited")) return;
  await globalState.update("visited", true);
  if (!window.tabGroups.activeTabGroup.activeTab) await open();
};
