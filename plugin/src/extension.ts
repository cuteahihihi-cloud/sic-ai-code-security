import * as vscode from 'vscode';
import { checkHealth } from './client';

const FIXED_LINE = 2; // dòng cố định (đếm từ 0) bị gạch chân trong bản hello world

export function activate(context: vscode.ExtensionContext): void {
  const diagnostics = vscode.languages.createDiagnosticCollection('sic');
  const status = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left);
  context.subscriptions.push(diagnostics, status);

  const scan = vscode.commands.registerCommand('sic.scan', async () => {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
      vscode.window.showWarningMessage('SIC: hãy mở một file code trước khi quét.');
      return;
    }

    const url = vscode.workspace.getConfiguration('sic').get<string>('serviceUrl', 'http://127.0.0.1:8000');
    try {
      const health = await checkHealth(url);
      status.text = `$(shield) SIC: ${health.status}`;
      status.tooltip = `AI Service tại ${url}`;
      status.show();
    } catch (err) {
      status.hide();
      vscode.window.showErrorMessage(
        `SIC: không kết nối được AI Service tại ${url}. Hãy chạy dịch vụ trước. (${(err as Error).message})`
      );
      return;
    }

    const doc = editor.document;
    const line = Math.min(FIXED_LINE, doc.lineCount - 1);
    const diag = new vscode.Diagnostic(
      doc.lineAt(line).range,
      'CWE-89 (giả lập): nối chuỗi vào câu SQL',
      vscode.DiagnosticSeverity.Warning
    );
    diag.source = 'SIC Code Assistant';
    diag.code = 'CWE-89';
    diagnostics.set(doc.uri, [diag]);
    vscode.window.showInformationMessage('SIC: quét xong (dữ liệu giả).');
  });

  context.subscriptions.push(scan);
}

export function deactivate(): void {}
