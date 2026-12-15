terraform {
  required_providers {
    multipass = {
      source  = "todoroff/multipass"
      version = "~> 2.0"
    }
  }
}

variable "kubeconfig_output_path" {
  description = "Path where kubeconfig file will be saved on the host"
  type        = string
  default     = "~/.kube/k3s-wuda.yaml"
}

resource "multipass_instance" "wuda" {
  name            = "wuda"
  image           = "24.04"
  cpus            = 2
  memory          = "4G"
  disk            = "20G"
  cloud_init_file = "${path.module}/cloud-init.yaml"
}

resource "multipass_file_download" "kubeconfig" {
  instance    = multipass_instance.wuda.name
  source      = "/home/ubuntu/kubeconfig"
  destination = pathexpand(var.kubeconfig_output_path)

  lifecycle {
    replace_triggered_by = [multipass_instance.wuda]
  }
}