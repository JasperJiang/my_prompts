require "fileutils"
require "yaml"

root = File.realpath("..", __dir__)
targets = {
  "codex" => File.join(Dir.home, ".agents/skills"),
  "claude" => File.join(Dir.home, ".claude/skills")
}

action = ARGV.shift
check = action == "install" && ARGV.delete("--check")
abort "用法：./install.sh [codex|claude] [--check] 或 ./uninstall.sh [codex|claude]" unless
  %w[install uninstall].include?(action) &&
  (ARGV.empty? || (ARGV.size == 1 && targets.key?(ARGV.first)))
targets.select! { |key, _| ARGV.include?(key) } unless ARGV.empty?

def validate(dir)
  header = File.read(File.join(dir, "SKILL.md"))[/\A---\r?\n(.*?)^---\s*$/m, 1]
  abort "缺少 YAML 头部：#{dir}" unless header
  meta = YAML.safe_load(header)
  config = YAML.safe_load(File.read(File.join(dir, "agents/openai.yaml")))
  abort "技能名不匹配：#{dir}" unless meta["name"] == File.basename(dir)
  abort "未限制为手动调用：#{dir}" unless
    meta["disable-model-invocation"] == true && config.dig("policy", "allow_implicit_invocation") == false
rescue Psych::Exception, SystemCallError, TypeError, NoMethodError => e
  abort "配置错误：#{dir}，#{e.message}"
end

skills = {}
Dir.chdir(root) do
  Dir.glob("plugins/*/skills/*/SKILL.md").sort.each do |file|
    dir = File.dirname(File.absolute_path(file))
    name = File.basename(dir)
    abort "缺少 j-skill- 前缀：#{name}" unless name.start_with?("j-skill-")
    abort "技能重名：#{name}" if skills.key?(name)
    validate(dir) unless action == "uninstall"
    skills[name] = dir
  end
end
abort "未找到 j-skill-* 技能" if skills.empty?

ok = true
targets.each_value do |base|
  FileUtils.mkdir_p(base) if action == "install" && !check
  skills.each do |name, source|
    dest = File.join(base, name)
    target = File.symlink?(dest) ? File.readlink(dest) : nil
    # 仅迁移这个仓库在插件化之前创建的回归技能链接。
    legacy = source == File.join(root, "plugins/j-regression/skills", name) &&
      target == File.join(root, "regression", name) && !File.exist?(target)
    if target == source || legacy
      if action == "uninstall"
        File.unlink(dest)
        puts "已移除 #{dest}"
      elsif legacy && check
        warn "旧链接待迁移，请运行 ./install.sh：#{dest}"
        ok = false
      elsif legacy
        FileUtils.ln_sf(source, dest)
        puts "已迁移 #{dest}"
      else
        puts "已关联 #{dest}"
      end
    elsif File.symlink?(dest) || File.exist?(dest)
      warn "同名冲突，已跳过 #{dest}"
      ok = false
    elsif check
      warn "尚未安装 #{dest}"
      ok = false
    elsif action == "install"
      File.symlink(source, dest)
      puts "已安装 #{dest}"
    end
  end
end
exit ok
