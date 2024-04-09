<!-- BEGIN_TF_DOCS -->
<p align="center">                                                                                                                                            
                                                                                
  <img src="https://github.com/StratusGrid/terraform-readme-template/blob/main/header/stratusgrid-logo-smaller.jpg?raw=true" />
  <p align="center">
    <a href="https://stratusgrid.com/book-a-consultation">Contact Us Test</a>
    <a href="https://stratusgrid.com/cloud-cost-optimization-dashboard">Stratusphere FinOps</a>
    <a href="https://stratusgrid.com">StratusGrid Home</a>
    <a href="https://stratusgrid.com/blog">Blog</a>
  </p>
</p>

# terraform-aws-limits-monitor

GitHub: [StratusGrid/terraform-aws-limits-monitor](https://github.com/StratusGrid/terraform-aws-limits-monitor)

Terraform module to deploy the [AWS Limit Monitor Solution](https://github.com/aws-solutions/aws-limit-monitor) for monitoring AWS service limits. It monitors limits across services supported by Amazon Trusted Advisor; in multiple regions and multiple AWS accounts. The solution integrates with Amazon SNS and Slack to notify customers for service limits approaching thresholds.

[Documentation](https://aws.amazon.com/solutions/implementations/limit-monitor/)

<span style="color:red">Note:</span> If you do the email subscription you will be required to confirm your subscription via email.

## Example - Email
```hcl
module "aws_limits" {
  source  = "StratusGrid/limits-monitor/aws"
  version = "1.0.2"

  email      = "team@example.com" # The Email you want to receive alerts at
  input_tags = merge(local.common_tags, {}) # Module input tags
}
```

## Example - Slack
```hcl
# https://api.slack.com/messaging/webhooks
resource "aws_ssm_parameter" "slack_webhook" {
  name      = "/${var.env_name}/${var.name_prefix}/service-limits/slack_webhook"
  type      = "String"
  value     = "https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX"
  overwrite = true
}

resource "aws_ssm_parameter" "slack_channel_key" {
  name      = "/${var.env_name}/${var.name_prefix}/service-limits/slack_channel_key"
  type      = "String"
  value     = "mychannelname" # Channel Name without the # https://docs.aws.amazon.com/solutions/latest/limit-monitor/deployment.html#step3
  overwrite = true
}

module "aws_limits" {
  source  = "StratusGrid/limits-monitor/aws"
  version = "1.0.2"

  # Backup Email Support - This is required
  email = "group@example.com" # The Email you want to receive alerts at

  # Slack Config SSM Parameter Values
  SlackHookURL = aws_ssm_parameter.slack_webhook.name
  SlackChannel = aws_ssm_parameter.slack_channel_key.name

  input_tags = merge(local.common_tags, {}) # Module input tags
}
```

---

## Requirements

| Name | Version |
|------|---------|
| <a name="requirement_terraform"></a> [terraform](#requirement\_terraform) | >= 1.0.0 |
| <a name="requirement_aws"></a> [aws](#requirement\_aws) | >= 3.72 |

## Resources

| Name | Type |
|------|------|
| [aws_cloudformation_stack.limit_monitor_slack](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/cloudformation_stack) | resource |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_accountlist"></a> [accountlist](#input\_accountlist) | List of comma-separated and double-quoted account numbers to monitor. If you leave this parameter blank, the solution will only monitor limits in the primary account. If you enter multiple secondary account IDs, you must also provide the primary account ID in this parameter. | `string` | `""` | no |
| <a name="input_email"></a> [email](#input\_email) | The email address to subscribe for SNS limit alert messages, leave blank if SNS alerts not needed. | `string` | `""` | no |
| <a name="input_input_tags"></a> [input\_tags](#input\_input\_tags) | Map of tags to apply to resources | `map(string)` | <pre>{<br>  "Developer": "StratusGrid",<br>  "Provisioner": "Terraform"<br>}</pre> | no |
| <a name="input_slackchannel"></a> [slackchannel](#input\_slackchannel) | SSM parameter key for the Slack channel. Leave blank if you do not wish to receive Slack notifications. | `string` | `""` | no |
| <a name="input_slackhookurl"></a> [slackhookurl](#input\_slackhookurl) | SSM parameter key for incoming Slack web hook URL. Leave blank if you do not wish to receive Slack notifications. | `string` | `""` | no |

## Outputs

No outputs.

---

## Contributors
- Borja Lopez [StratusChris](https://github.com/borjalopez-sg)
- Wesley Kirkland [wesleykirklandsg](https://github.com/wesleykirklandsg)

<span style="color:red">Note:</span> Manual changes to the README will be overwritten when the documentation is updated. To update the documentation, run `terraform-docs -c .config/.terraform-docs.yml .`
<!-- END_TF_DOCS -->