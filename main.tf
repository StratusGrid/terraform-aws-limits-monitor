resource "aws_cloudformation_stack" "limit_monitor_slack" {
  name = "limit-monitor"
  tags = merge(var.input_tags, local.common_tags)
  parameters = {
    AccountList  = var.accountlist
    SNSEmail     = var.email
    SlackChannel = var.slackchannel
    SlackHookURL = var.slackhookurl
  }
  capabilities = ["CAPABILITY_IAM"]

  # Upstream: https://s3.amazonaws.com/solutions-reference/limit-monitor/v5.3.5/limit-monitor.template
  # For upgrades, replace the version in the URL and preserve SummaryDDB deletion protection.
  template_body = jsonencode(jsondecode(file("${path.module}/templates/limit-monitor-v5.3.5.json")))
}
