#!/usr/bin/env ruby
# frozen_string_literal: true

require 'fileutils'
require 'ipaddr'
require 'optparse'
require 'tempfile'
require 'tmpdir'
require 'yaml'

SATURN = '土星通信'
LEGACY_SATURN = '土星下载'
FALLBACK = '🐟 漏网之鱼'
TAGSS = '🛫 TAGSS'
MEDIA_GROUPS = ['🌍 国外媒体', '🎬 Netflix', '🎬 DisneyPlus'].freeze
DOWNLOAD_PORT = 17_891
SATURN_RULES = [
  "DOMAIN-SUFFIX,huggingface.co,#{SATURN}",
  "DOMAIN-SUFFIX,hf.co,#{SATURN}",
  "GEOSITE,youtube,#{SATURN}",
  "PROCESS-NAME,Telegram,#{SATURN}",
  "GEOSITE,telegram,#{SATURN}",
  "GEOIP,telegram,#{SATURN},no-resolve"
].freeze
SKILL_ROOT = File.expand_path('..', __dir__)

class ConfigurationError < StandardError; end

def load_yaml(path)
  value = YAML.safe_load(File.binread(path), aliases: true)
  raise ConfigurationError, '输入必须是完整的 Mihomo YAML 配置' unless value.is_a?(Hash)

  value
rescue Psych::Exception
  raise ConfigurationError, 'YAML 解析失败。请在本机检查输入文件结构'
end

def list(config, key)
  value = config[key]
  raise ConfigurationError, "缺少有效的 #{key} 列表" unless value.is_a?(Array)

  value
end

def validate_names(entries, label)
  unless entries.all? { |entry| entry.is_a?(Hash) && entry['name'].is_a?(String) && !entry['name'].strip.empty? }
    raise ConfigurationError, "#{label}存在无名条目"
  end
  names = entries.map { |entry| entry.fetch('name') }
  raise ConfigurationError, "#{label}存在重名" unless names.uniq.size == names.size
end

def covered_custom_rule?(rules, parts)
  rules.any? do |rule|
    type, value, target = rule.split(',', 4)
    next false unless target == parts[2]
    next true if type == parts[0] && value == parts[1]

    type == 'DOMAIN-SUFFIX' && %w[DOMAIN DOMAIN-SUFFIX].include?(parts[0]) && parts[1].end_with?(".#{value}")
  end
end

def restore_google(config, groups)
  google = load_yaml(File.join(SKILL_ROOT, 'google-rules.yaml'))
  definition = google.fetch('proxy_group')
  google_name = definition.fetch('name')
  return if groups.any? { |group| group['name'] == google_name }

  source = groups.find { |group| group['name'] == definition.fetch('source') }
  anchor = groups.index { |group| group['name'] == definition.fetch('insert_after') }
  unless source && anchor && %w[proxies use include-all include-all-proxies include-all-providers].any? { |k| source[k] }
    raise ConfigurationError, '无法从海外 AI 组恢复 Google 专用组'
  end
  groups.insert(anchor + 1, source.merge('name' => google_name))

  rules = config.fetch('rules')
  ai_rules = google.fetch('rules').map { |rule| rule.join(',') }
  anchor = rules.rindex { |rule| rule.split(',').last(2).include?(source.fetch('name')) }
  rules.insert(anchor ? anchor + 1 : rules.index { |rule| rule.start_with?('MATCH,') } || rules.length,
               *ai_rules.reject { |rule| rules.include?(rule) })

  google.fetch('override_rules').each do |parts|
    positions = rules.each_index.select { |i| rules[i].split(',', 3).take(2) == parts.take(2) }
    if positions.empty?
      position = rules.index { |r| r.start_with?('GEOIP,CN,') } || rules.index { |r| r.start_with?('MATCH,') }
      rules.insert(position || rules.length, parts.join(','))
    else
      positions.each do |i|
        fields = rules[i].split(',')
        fields[2] = parts[2]
        rules[i] = fields.join(',')
      end
    end
  end

  custom = load_yaml(File.join(SKILL_ROOT, 'custom-rules.yaml')).fetch('rules')
  prefix = custom.each_with_object([]) do |rule, result|
    parts = rule.last == '🙂 TAGSS' ? rule.take(2) + [TAGSS] : rule
    result << parts.join(',') unless covered_custom_rule?(rules, parts)
  end
  rules.unshift(*prefix)
end

def valid_remote_node?(node)
  return false unless %w[type server].all? { |key| node[key].is_a?(String) && !node[key].strip.empty? }
  return false unless node['port'].to_s.match?(/\A\d+\z/) && (1..65_535).cover?(node['port'].to_i)

  node['type'] != 'trojan' || (node['password'].is_a?(String) && !node['password'].strip.empty?)
end

def hostname?(server)
  IPAddr.new(server)
  false
rescue IPAddr::InvalidAddressError
  server.match?(/\A[a-z0-9_-]+(?:\.[a-z0-9_-]+)+\.?\z/i)
end

def saturn_nodes(config)
  nodes = list(config, 'proxies')
  validate_names(nodes, '土星节点')
  if nodes.empty? || !nodes.all? { |node| valid_remote_node?(node) }
    raise ConfigurationError, '土星节点列表为空或包含不完整的远程节点。上次输出已保留'
  end

  nodes.map { |node| node.merge('name' => "土星 · #{node.fetch('name')}") }
end

def update_dns(config, nodes)
  dns = config.fetch('dns', {})
  unless dns.is_a?(Hash) && dns.fetch('fake-ip-filter-mode', 'blacklist') == 'blacklist' &&
         dns.fetch('fake-ip-filter', []).is_a?(Array)
    raise ConfigurationError, 'DNS 的 Fake-IP 过滤模式已变化，需要单独核对'
  end
  hosts = nodes.map { |node| node.fetch('server') }.select { |host| hostname?(host) }.uniq
  dns['fake-ip-filter'] = (dns.fetch('fake-ip-filter', []) + hosts).uniq
  config['dns'] = dns
  hosts.size
end

def merge_config(base, saturn)
  groups = list(base, 'proxy-groups')
  proxies = base.fetch('proxies', [])
  rules = list(base, 'rules')
  unless proxies.is_a?(Array) && rules.all? { |r| r.is_a?(String) }
    raise ConfigurationError, 'TAGSS 节点或规则结构已变化'
  end
  validate_names(groups, 'TAGSS 策略组')
  validate_names(proxies, 'TAGSS 节点')
  group_names = groups.map { |group| group.fetch('name') }
  if (group_names & [SATURN, LEGACY_SATURN]).any?
    raise ConfigurationError, '请使用未融合的 TAGSS 原订阅配置'
  end
  required_groups = [TAGSS, FALLBACK] + MEDIA_GROUPS
  unless required_groups.all? { |name| groups.any? { |group| group['name'] == name && group['type'] == 'select' } }
    raise ConfigurationError, 'TAGSS 的主策略、兜底组或媒体组已改名或改类型，需先核对分流'
  end

  restore_google(base, groups)
  nodes = saturn_nodes(saturn)
  proxy_names = proxies.map { |proxy| proxy.fetch('name') }
  occupied_names = proxy_names + groups.map { |group| group.fetch('name') } + base.fetch('proxy-providers', {}).keys
  if occupied_names.include?(SATURN) || nodes.any? { |node| occupied_names.include?(node.fetch('name')) }
    raise ConfigurationError, '土星与 TAGSS 存在名称冲突'
  end

  groups.each do |group|
    name = group.fetch('name')
    if MEDIA_GROUPS.include?(name)
      group['proxies'] = [SATURN]
    elsif group['type'] == 'select'
      choices = group.fetch('proxies', [])
      raise ConfigurationError, 'TAGSS 策略组选项格式已变化' unless choices.is_a?(Array)

      if name == FALLBACK
        raise ConfigurationError, 'TAGSS 兜底默认策略已变化' unless choices.first == TAGSS

        group['proxies'] = [TAGSS, SATURN] + choices.drop(1)
      elsif !choices.empty?
        group['proxies'] = choices + [SATURN]
      end
    end
  end

  listeners = base.fetch('listeners', []) || []
  inbounds = %w[port socks-port mixed-port redir-port tproxy-port]
  if !listeners.is_a?(Array) ||
     listeners.any? { |listener| listener['name'] == 'saturn-download' || listener['port'].to_s == DOWNLOAD_PORT.to_s } ||
     inbounds.any? { |key| base[key].to_s == DOWNLOAD_PORT.to_s }
    raise ConfigurationError, '专用下载入口与 TAGSS 配置冲突'
  end

  groups << { 'name' => SATURN, 'type' => 'select', 'proxies' => nodes.map { |n| n.fetch('name') } }
  base['proxies'] = proxies + nodes
  base['listeners'] = listeners + [{ 'name' => 'saturn-download', 'type' => 'mixed',
                                      'listen' => '127.0.0.1', 'port' => DOWNLOAD_PORT, 'proxy' => SATURN }]
  youtube_ads, other_rules = rules.partition { |rule| rule.start_with?('DOMAIN,ads.youtube.com,') }
  base['rules'] = SATURN_RULES.take(2) + youtube_ads + SATURN_RULES.drop(2) + other_rules
  [proxy_names.size, nodes.size, update_dns(base, nodes)]
end

def validate_file(path, mihomo, geo_dir)
  Dir.mktmpdir('flclash-validate-') do |dir|
    %w[GEOIP.dat GEOSITE.dat GEOIP.metadb Country.mmdb ASN.mmdb].each do |name|
      source = File.join(geo_dir, name)
      FileUtils.cp(source, dir) if File.file?(source)
    end
    log = File.join(dir, 'mihomo.log')
    unless system(mihomo, '-t', '-d', dir, '-f', path, out: log, err: [:child, :out])
      raise ConfigurationError, 'Mihomo 校验失败，上次输出已保留。请检查节点、规则及 Geo 数据'
    end
  end
end

def options_from_cli
  options = {}
  parser = OptionParser.new do |cli|
    cli.banner = '用法: ruby refresh_flclash.rb --tagss YAML --saturn YAML --output YAML --mihomo BIN --geo-dir DIR [--replace]'
    %w[tagss saturn output mihomo geo-dir].each do |key|
      cli.on("--#{key} 路径") { |value| options[key] = File.expand_path(value) }
    end
    cli.on('--replace') { options['replace'] = true }
    cli.on('-h', '--help') { puts cli; exit }
  end
  parser.parse!
  required = %w[tagss saturn output mihomo geo-dir]
  unless ARGV.empty? && required.all? { |key| options[key] }
    raise ConfigurationError, '参数不全，请运行 --help'
  end

  options
end

def run
  options = options_from_cli
  output = options.fetch('output')
  parent = File.dirname(output)
  tagss_path, saturn_path = options.values_at('tagss', 'saturn').map { |path| File.realpath(path) }
  if File.symlink?(output) || (File.exist?(output) &&
     [tagss_path, saturn_path].any? { |input| File.identical?(output, input) })
    raise ConfigurationError, '输出必须是独立文件，不能指向输入'
  end
  if (File.realpath(parent).split(File::SEPARATOR) & %w[com.follow.clash com.tidalab.client]).any?
    raise ConfigurationError, '请在应用配置目录之外生成融合版'
  end
  raise ConfigurationError, '输出已存在，使用 --replace 更新' if File.exist?(output) && !options['replace']

  base = load_yaml(tagss_path)
  counts = merge_config(base, load_yaml(saturn_path))
  Tempfile.create(['.flclash-fusion-', '.yaml'], parent) do |candidate|
    candidate.chmod(0o600)
    candidate.write(YAML.dump(base))
    candidate.flush
    candidate.fsync
    validate_file(candidate.path, options.fetch('mihomo'), options.fetch('geo-dir'))
    if options['replace']
      File.rename(candidate.path, output)
    else
      # link 在目标已存在时失败，避免并发覆盖。
      File.link(candidate.path, output)
    end
  end
  puts "已通过 Mihomo 校验。TAGSS 本地节点 #{counts[0]}，土星节点 #{counts[1]}，Fake-IP 排除域名 #{counts[2]}。"

rescue ConfigurationError => e
    warn e.message
    exit 1
rescue OptionParser::ParseError, SystemCallError, KeyError, TypeError, NoMethodError
    warn '无法生成融合配置。请检查参数、文件路径、Mihomo 和输入配置结构'
    exit 1
end

run if $PROGRAM_NAME == __FILE__
