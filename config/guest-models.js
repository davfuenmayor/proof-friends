// Set defaults only; OpenCode keeps a guest's explicit model selection.
export default {
  id: "proof-friends-guest-models",
  async setup(ctx) {
    await ctx.model.transform(editor => {
      const preferences = [
        ["openai", /^gpt-(\d+)(?:\.(\d+))?-terra$/],
        ["openrouter", /^openai\/gpt-(\d+)(?:\.(\d+))?-terra$/],
        ["anthropic", /^claude-sonnet-(\d+)(?:-(\d+))?$/],
        ["claude-agent", /^sonnet$/],
        ["opencode", /^deepseek-v4\.1-flash-free$/]
      ];
      for (const [provider, pattern] of preferences) {
        const models = editor.list(provider)
          .filter(model => model.enabled !== false && pattern.test(model.id))
          .sort((a, b) => b.id.localeCompare(a.id, undefined, {numeric: true}));
        if (models.length) {
          editor.default.set(provider, models[0].id);
          break;
        }
      }
    });
  }
};
