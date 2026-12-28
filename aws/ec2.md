# Amazon EC2 — Complete Notes

## 1. What is Amazon EC2?

Amazon Elastic Compute Cloud (EC2) provides virtual servers in AWS.

Use cases:
- Host websites and web applications.
- Run backend services and APIs.
- Deploy Docker containers.
- Run databases and other workloads.
- Development, testing and computation.

Think of EC2 as renting a computer in AWS's data center.

### Important EC2 components

| Component | Meaning |
|---|---|
| Instance | Virtual server |
| AMI | Template used to launch an instance |
| Instance type | Defines CPU, RAM and networking capacity |
| EBS | Persistent block storage |
| ENI | Virtual network interface |
| Security Group | Virtual firewall |
| Key pair | SSH authentication |
| User Data | Startup script |
| IAM Role | Grants AWS permissions to the instance |

---

## 2. AMI (Amazon Machine Image)

An AMI is a template used to launch EC2 instances.

It contains:
- Operating system.
- Preconfigured software.
- Required configuration.
- Root volume information.

Examples:
- Ubuntu Server
- Amazon Linux 2023
- Red Hat Enterprise Linux
- Windows Server

You select an AMI when launching an EC2 instance.

You can also create your own AMI from an existing instance and use it to launch similar instances.

---

## 3. EC2 Instance Types

An instance type determines the hardware resources available to your virtual machine.

| Family | Purpose | Example workload |
|---|---|---|
| T | Burstable general purpose | Small websites, development |
| M | Balanced compute and memory | Application servers |
| C | Compute optimized | CPU-intensive applications |
| R | Memory optimized | In-memory databases |
| X | High memory | Large memory workloads |
| I | Storage optimized | High I/O workloads |
| P | GPU optimized | Machine learning and HPC |
| G | GPU optimized | Graphics and inference |

Examples:
- t3.micro
- t3.small
- t4g.micro
- m7i.large
- c7i.large

### Instance naming

Example: `t3.micro`

- `t` = instance family.
- `3` = generation.
- `micro` = instance size.

### Burstable instances

T-family instances use CPU credits.

They provide baseline CPU performance and can burst above that baseline when needed.

Useful for workloads with occasional CPU spikes.

---

## 4. EC2 Pricing Models

### On-Demand
- Pay based on usage.
- No long-term commitment.
- Flexible.
- Good for learning and experimentation.

### Reserved Instances
- Commit to one or three years.
- Discount on eligible instance usage.

### Savings Plans
- Commit to a certain amount of compute usage per hour.
- One- or three-year commitment.
- More flexible than traditional Reserved Instances in many cases.

### Spot Instances
- Use spare AWS compute capacity at discounted prices.
- Can be interrupted by AWS.
- Suitable for fault-tolerant workloads.

### Dedicated Hosts
- Physical servers dedicated to your use.
- Useful for licensing and compliance requirements.

**For learning:** On-Demand is generally the simplest option, but monitor usage and terminate resources when finished.

---

## 5. EC2 Storage — EBS vs Instance Store

### EBS (Elastic Block Store)

EBS provides persistent block storage for EC2.

Think of it as a virtual hard disk.

Characteristics:
- Data persists independently of the running instance.
- Can survive instance stop/start.
- Can be detached and attached to another compatible instance.
- Supports snapshots.
- Commonly used for root filesystems and application data.

### EBS Volume Types

![Creating an EBS Volume in AWS Console](../static/volume_creation_handson.png)

| Type | Purpose |
|---|---|
| gp3 | General-purpose SSD; common default choice |
| gp3a | General Purpose Adaptive SSD |
| gp2 | Older general-purpose SSD |
| io1 / io2 / io2a | High-performance SSD with provisioned IOPS |
| st1 | Throughput-optimized HDD |
| sc1 | Cold HDD |
| standard | Magnetic (previous generation) |

> **AZ Constraint:** An EBS volume lives in a specific **Availability Zone** (e.g., `ap-south-1a`) and can only attach to an EC2 instance in that same AZ (unless using the optional Multi-AZ configuration).

### Root Volume

When you launch an EC2 instance, AWS normally creates a root EBS volume from the selected AMI.

The operating system lives on this volume.

You can configure its size and type during launch.

**Important:** The default `DeleteOnTermination` setting for an automatically created root volume is generally enabled.

Therefore, terminating an instance normally deletes its root EBS volume too.

### Instance Store

Instance Store provides temporary block storage physically associated with the host.

- Very fast.
- Ephemeral.
- Data can be lost when the instance stops, terminates or is affected by host failure, depending on instance type and lifecycle event.

### EBS vs Instance Store

| Feature | EBS | Instance Store |
|---|---|---|
| Persistence | Persistent | Temporary |
| Independent lifecycle | Yes | No |
| Detachable | Yes | No |
| Snapshots | Supported | Not directly |
| Common use | OS, databases, application data | Temporary/cache data |

### EBS Snapshots

Snapshots are point-in-time backups of EBS volumes.

They are stored in AWS-managed storage.

Deleting an EBS volume does not automatically delete snapshots already created from it.

#### Encrypting an Unencrypted EBS Volume (Hands-On)

![Encrypting an unencrypted EBS snapshot during copy](../static/encrypting_unencrpted_snapshot_handson.png)

You cannot encrypt an existing unencrypted EBS volume directly in place. Instead:
1. Create a snapshot of the unencrypted EBS volume.
2. Choose **Copy snapshot** and check **Encrypt this snapshot**, selecting a KMS key (e.g., `(default) aws/ebs`).
3. Create a new EBS volume from that encrypted snapshot (in the target AZ).
4. Attach the new encrypted EBS volume to your EC2 instance.

---

## 6. EC2 Lifecycle

### Launch
Create an instance using an AMI and selected configuration.

### Running
The instance is active and can execute workloads.

### Stop
- Instance is shut down.
- EBS data normally remains.
- Instance compute charges stop.
- Storage and other applicable charges continue.
- Automatically assigned public IPv4 address is released.

### Start
- Instance starts again.
- EBS data remains.
- Automatically assigned public IPv4 address may change.
- Private IP normally remains the same.

### Reboot
Restarts the operating system.

Generally, the instance remains on the same host and retains its public IPv4 address.

### Hibernate
Saves the instance's RAM contents to the root EBS volume and stops it.

Supported only by eligible instance configurations.

### Terminate
Permanently deletes the instance.

- Cannot normally be restarted.
- Root EBS volume is deleted if `DeleteOnTermination` is enabled.
- Automatically assigned public IPv4 is released.
- Elastic IP is not automatically released.
- Security groups and subnets remain.

**Remember:** Stop is temporary. Terminate is permanent.

---

## 7. User Data

User Data allows you to provide startup scripts when launching EC2.

It is commonly used to install software and configure a server automatically.

Example for Ubuntu:

```bash
#!/bin/bash

apt update -y
apt install nginx -y

systemctl enable nginx
systemctl start nginx
```

Important:
- User Data normally runs on the first boot by default.
- It runs with root privileges.
- You can configure scripts to run on subsequent boots, but this requires additional configuration.
- Don't put long-term secrets directly in User Data.

Useful for automating initial server setup.

---

## 8. IAM Roles for EC2

An EC2 instance may need access to AWS services.

For example:
- Read files from S3.
- Push logs to CloudWatch.
- Pull Docker images from ECR.
- Retrieve secrets from Secrets Manager.

Don't store permanent AWS access keys on EC2.

Instead, create an IAM Role and attach the required permissions.

### How it works

1. Create an IAM role.
2. Set its trusted entity to EC2.
3. Attach a permissions policy.
4. Attach the role to EC2 through an instance profile.
5. EC2 obtains temporary credentials through the instance metadata service.

### Trust Policy vs Permissions Policy

| Policy | Purpose |
|---|---|
| Trust policy | Defines who can assume the role |
| Permissions policy | Defines what the role can do |

Example permissions:

```text
s3:GetObject
s3:ListBucket
```

The EC2 instance can access permitted S3 resources without storing permanent credentials.

Use least privilege.

---

# 9. EC2 Networking — Important

Understand this relationship:

**VPC → Subnet → ENI → EC2**

## 9.1 VPC

A Virtual Private Cloud is your logically isolated network in AWS.

Example:

```text
VPC: 172.31.0.0/16
```

You define its IP address range using CIDR.

Every subnet must have an IP range contained within the VPC CIDR.

## 9.2 Subnet

A subnet is a smaller IP address range inside a VPC.

Example:

```text
VPC:      172.31.0.0/16

Subnet A: 172.31.0.0/20
Subnet B: 172.31.16.0/20
Subnet C: 172.31.32.0/20
```

Important:
- A subnet belongs to exactly one VPC.
- A subnet belongs to exactly one Availability Zone.
- An EC2 instance is launched into a subnet.
- Subnets organize resources and separate network tiers.

### Public vs Private Subnet

A public subnet has a route to an Internet Gateway.

Example route table:

```text
Destination       Target

172.31.0.0/16     local
0.0.0.0/0         igw-xxxxxxxx
```

A private subnet does not have a direct route to an Internet Gateway.

A private subnet may use a NAT Gateway for outbound internet connectivity.

**Important:** A subnet is not automatically public just because it has an EC2 instance with a public IP.

## 9.3 Internet Gateway (IGW)

An Internet Gateway allows communication between resources in a VPC and the internet.

Important:
- It is attached to a VPC.
- A route to the IGW is required for internet routing.
- A public IPv4 address is also needed for direct IPv4 internet communication with an EC2 instance.

An IGW itself has no hourly attachment charge.

## 9.4 ENI — Elastic Network Interface

An ENI is a virtual network card.

Think of it like the Wi-Fi or Ethernet card in your computer.

It contains:
- Private IPv4 addresses.
- Optional public IPv4 association.
- MAC address.
- Security group associations.
- Subnet and VPC association.

### Is an ENI created automatically?

Yes.

When you launch an EC2 instance, AWS normally creates and attaches a primary ENI.

The primary interface is commonly named:

```text
eth0
```

You can also create additional ENIs and attach them to EC2 instances.

### Relationship

```text
VPC
 |
 +-- Subnet
      |
      +-- ENI
           |
           +-- Private IP
           +-- Security Groups
           +-- Public IPv4 association (optional)
           |
           +-- EC2 Instance
```

Important:
- An ENI belongs to a subnet.
- An ENI must be in the same VPC as the instance to which it is attached.
- An instance can have multiple ENIs if its instance type supports them.
- Security groups are associated with ENIs.

## 9.5 Private IPv4 Address

A private IP is used for communication inside private networks.

Example:

```text
172.31.5.20
```

It is not directly reachable from the public internet.

The primary private IPv4 address normally remains associated with the ENI across instance stop/start.

## 9.6 Public IPv4 Address

A public IPv4 address makes an instance reachable over IPv4 from the internet, provided routing and security rules allow it.

Example:

```text
Private IP: 172.31.5.20
Public IP: 13.x.x.x
```

AWS can automatically assign a public IPv4 address when launching an instance.

Important:
- Automatically assigned public IPs are generally released when an instance is stopped or terminated.
- A new public IPv4 address may be assigned when the instance starts again.
- AWS charges for public IPv4 addresses.

## 9.7 Elastic IP (EIP)

An Elastic IP is a static public IPv4 address allocated to your AWS account.

It remains under your control until you release it.

You can associate it with:
- An EC2 instance.
- A network interface.
- A private IPv4 address on a network interface.

Behind the scenes, associating an EIP with an EC2 instance associates it with the instance's primary ENI and private IPv4 address.

Example:

```text
EC2
 |
 +-- Primary ENI
       |
       +-- Private IP: 172.31.5.20
       |
       +-- Elastic IP: 13.x.x.x
```

### Public IP vs Elastic IP

| Feature | Automatically assigned public IP | Elastic IP |
|---|---|---|
| Static | No | Yes |
| Survives stop/start | No | Yes |
| Allocated to account | No, assigned automatically | Yes |
| Can be moved to another instance | Not as an account-owned allocation | Yes |
| Public IPv4 charges | Yes | Yes |

You do not need an Elastic IP for every EC2 instance.

Use it when you need a stable public IPv4 address.

## 9.8 Security Groups (SG)

A Security Group is a virtual firewall controlling traffic to and from network interfaces.

It contains:
- Inbound rules.
- Outbound rules.

### Inbound

Controls incoming traffic.

| Type | Port | Source |
|---|---:|---|
| SSH | 22 | Your public IP |
| HTTP | 80 | 0.0.0.0/0 |
| HTTPS | 443 | 0.0.0.0/0 |

### Outbound

Controls outgoing traffic.

Default outbound rule generally allows all outbound traffic.

### Important characteristics

- Security Groups are stateful.
- They support allow rules only.
- There are no explicit deny rules.
- Return traffic for allowed connections is automatically permitted.
- Multiple security groups can be attached to an ENI.
- A security group can be associated with multiple ENIs.

### Default Security Group

AWS creates a default security group for each VPC.

Its default inbound rules allow traffic from resources associated with the same security group.

It does not automatically allow SSH from your laptop.

You can modify its rules, but cannot delete it.

## 9.9 Network ACL (NACL)

A Network ACL is a firewall applied at the subnet level.

| Security Group | NACL |
|---|---|
| ENI level | Subnet level |
| Stateful | Stateless |
| Allow rules only | Allow and deny rules |
| Return traffic automatically allowed | Return traffic needs appropriate rules |
| Rules evaluated together | Rules evaluated by rule number |

For most ordinary EC2 setups, Security Groups are the primary firewall you configure.

## 9.10 Route Table

A route table determines where network traffic goes.

Example:

```text
Destination       Target

172.31.0.0/16     local
0.0.0.0/0         igw-xxxxxxxx
```

- `local` allows communication within the VPC CIDR.
- `0.0.0.0/0` represents all IPv4 destinations.
- `igw-xxxxxxxx` sends matching traffic through the Internet Gateway.

A subnet is associated with a route table.

## 9.11 NAT Gateway

A NAT Gateway allows instances in private subnets to initiate outbound internet connections.

```text
Private EC2
     |
     v
NAT Gateway
     |
     v
Internet Gateway
     |
     v
Internet
```

Use cases:
- Download software updates.
- Pull public container images.
- Access external APIs.

A NAT Gateway does not allow unsolicited internet connections to directly reach the private instance.

**Cost warning:** NAT Gateways have hourly charges and data-processing charges.

---

# 10. How to SSH into EC2

EC2 commonly uses SSH for Linux server administration.

### Step 1: Download the key pair

When launching EC2, AWS can create a key pair.

You download the private key, usually `.pem`.

Never share or commit this private key.

### Step 2: Set permissions

```bash
chmod 400 my-key.pem
```

### Step 3: Connect

For Ubuntu:

```bash
ssh -i my-key.pem ubuntu@PUBLIC_IP
```

For Amazon Linux:

```bash
ssh -i my-key.pem ec2-user@PUBLIC_IP
```

### SSH troubleshooting

Check:
- EC2 is running.
- You are using the correct public IP.
- Security Group permits inbound TCP port 22.
- Username matches the AMI.
- Private key matches the instance's key pair.
- Network routing allows connectivity.

### GitHub Actions SSH deployment

For your DevBoard project, the SSH private key is stored in GitHub Secrets.

Example:

```yaml
- name: SSH to EC2 and deploy
  uses: appleboy/ssh-action@v1
  with:
    host: ${{ vars.SERVER_HOST }}
    username: ${{ vars.SERVER_USERNAME }}
    key: ${{ secrets.SERVER_SSH_KEY }}
    script: |
      cd /home/ubuntu/app/devboard/devboard-tracker
      bash deploy.sh
```

Use a pinned, verified action version or commit SHA in production rather than an unpinned `@master` reference.

---

# 11. EC2 and Docker Deployment

There are two common deployment approaches.

## Approach A: EC2 pulls source code

```text
Developer
   |
   v
GitHub
   |
   v
GitHub Actions
   |
   v
SSH into EC2
   |
   v
Git pull
   |
   v
Docker Compose build
   |
   v
Run containers
```

EC2 needs:
- Git.
- Docker Engine.
- Docker Compose.
- Repository access.

Example:

```bash
#!/bin/bash
set -e

cd /home/ubuntu/app/devboard/devboard-tracker

git pull origin advanced

docker compose up -d --build
```

## Approach B: GitHub Actions builds Docker images

```text
Developer
   |
   v
GitHub
   |
   v
GitHub Actions
   |
   +-- Checkout source
   |
   +-- Test application
   |
   +-- Build Docker images
   |
   +-- Push images to Docker Hub/ECR
   |
   v
SSH into EC2
   |
   v
docker compose pull
   |
   v
docker compose up -d
```

EC2 needs:
- Docker Engine.
- Docker Compose.
- Access to the image registry.

EC2 does not need Git or application source code for this approach.

### deploy.sh in devboard project

```bash
#!/bin/bash
set -e

cd /home/ubuntu/app/devboard/devboard-tracker

echo "Pulling latest Docker images..."
docker compose pull

echo "Starting containers..."
docker compose up -d

echo "Deployment completed!"
```

### Why use set -e?

It stops the script when a command fails.

Without it, later commands may execute even after an earlier command failed.

### Docker permission issue

If you get:

```text
permission denied while trying to connect
to the Docker daemon socket
```

Add the user to the Docker group:

```bash
sudo usermod -aG docker ubuntu
```

Log out and reconnect.

**Security:** Membership in the Docker group effectively grants root-level privileges.

### Access your application

If Docker Compose maps:

```yaml
ports:
  - "8080:4173"
```

Then access:

```text
http://EC2_PUBLIC_IP:8080
```

You also need:
- A public IPv4 address.
- Correct route through an Internet Gateway.
- An inbound Security Group rule for port 8080.

For production, prefer HTTPS and a reverse proxy or load balancer rather than exposing application development ports directly.

---

# 12. High Availability and Scaling

### Availability Zones

An Availability Zone is an isolated location within an AWS Region.

Deploying EC2 instances in multiple AZs improves availability.

### Auto Scaling Group (ASG)

Automatically adjusts the number of EC2 instances based on scaling policies or desired capacity.

Benefits:
- Handles changing demand.
- Replaces unhealthy instances.
- Maintains desired capacity.

### Elastic Load Balancer (ELB)

Distributes incoming traffic across multiple targets.

Common types:

| Type | Purpose |
|---|---|
| ALB | HTTP/HTTPS and application-layer routing |
| NLB | High-performance Layer 4 traffic |
| GWLB | Network appliance workloads |

Typical architecture:

```text
Internet
   |
   v
Application Load Balancer
   |
   v
Auto Scaling Group
   |
   +-- EC2 in AZ-A
   |
   +-- EC2 in AZ-B
```

---

# 13. AWS EC2 Costs — What Costs and What Doesn't?

## Resources that generally incur charges

| Resource | Cost behavior |
|---|---|
| EC2 instance | Compute charges while running |
| EBS volumes | Provisioned storage charges |
| EBS snapshots | Snapshot storage charges |
| Public IPv4 address | Hourly charge |
| Elastic IP | Public IPv4 hourly charge |
| NAT Gateway | Hourly + data-processing charges |
| Load Balancer | Hourly + capacity/usage charges |
| Data transfer | Depends on traffic direction and destination |
| RDS | Database instance + storage and other charges |
| ECR | Image storage and data transfer |
| CloudWatch | Some metrics, logs, alarms and ingestion can cost money |
| Route 53 | Hosted zones and DNS queries can incur charges |

## Resources that generally have no direct hourly charge

| Resource | Direct charge |
|---|---|
| VPC | No |
| Subnet | No |
| Route Table | No |
| Security Group | No |
| Network ACL | No |
| Internet Gateway | No hourly attachment charge |
| ENI itself | No separate hourly charge in ordinary EC2 use |
| IAM Users | No |
| IAM Groups | No |
| IAM Roles | No |
| IAM Policies | No |
| EC2 key pairs | No |

**Important:** A free networking resource does not mean all traffic through it is free. Data transfer and related services can still incur charges.

### Public IPv4 pricing

AWS's published standard public IPv4 rate is:

```text
$0.005 per IP per hour
```

For a continuously allocated address over 30 days:

```text
0.005 × 24 × 30 = $3.60
```

This applies to both in-use and idle public IPv4 addresses.

### EBS pricing

EBS storage is generally charged based on provisioned GB-month until the volume is released.

Stopping an instance does not stop EBS storage charges.

### NAT Gateway pricing

NAT Gateway has:
- Hourly availability charges.
- Data-processing charges.
- Potential additional data transfer charges.

Avoid leaving a NAT Gateway running for simple learning exercises.

### Important cost distinction

| Action | What happens to charges? |
|---|---|
| Stop EC2 | Compute charges stop; EBS and other resources may still cost |
| Terminate EC2 | Compute charges stop; root volume usually deleted if configured |
| Delete EBS volume | Stops charges for that volume |
| Delete snapshot | Stops future storage charges for that snapshot data |
| Release Elastic IP | Stops its public IPv4 charge |
| Delete NAT Gateway | Stops its hourly and future processing charges |
| Delete security group | No meaningful direct cost saving |
| Delete subnet | No meaningful direct cost saving |

---

# 14. EC2 Cleanup Checklist

After completing a practice deployment:

1. Terminate the EC2 instance.
2. Check for leftover EBS volumes.
3. Check EBS snapshots.
4. Check Elastic IPs and release unused allocations.
5. Check NAT Gateways.
6. Check Load Balancers.
7. Check RDS databases.
8. Check ECR image storage.
9. Check CloudWatch logs.
10. Check AWS Billing.

### What happens to automatically created resources?

| Resource | Typical behavior after EC2 termination |
|---|---|
| Primary ENI | Deleted if DeleteOnTermination is enabled |
| Root EBS volume | Deleted if DeleteOnTermination is enabled |
| Automatically assigned public IP | Released |
| Elastic IP | Remains allocated until released |
| Security Group | Remains |
| Subnet | Remains |
| VPC | Remains |
| Route Table | Remains |
| Internet Gateway | Remains |

Always verify the actual resource state rather than assuming automatic deletion.

---

# 15. Practical EC2 Launch Checklist

Before launching:

- [ ] Select the AWS Region.
- [ ] Choose an AMI.
- [ ] Select an instance type.
- [ ] Select the VPC.
- [ ] Select the subnet and Availability Zone.
- [ ] Configure public IPv4 assignment if needed.
- [ ] Configure the Security Group.
- [ ] Select or create a key pair.
- [ ] Configure EBS volume size and type.
- [ ] Attach an IAM role if AWS permissions are required.
- [ ] Configure User Data if initial setup automation is required.
- [ ] Review estimated costs.
- [ ] Launch the instance.

After launching:

- [ ] Verify instance state.
- [ ] Check public and private IPs.
- [ ] Check ENI and Security Group.
- [ ] Connect using SSH.
- [ ] Install required software.
- [ ] Deploy the application.
- [ ] Test connectivity.
- [ ] Monitor logs and resource usage.
- [ ] Clean up resources after practice.

---

# 16. Key Concepts to Remember

1. EC2 is the virtual server.
2. AMI is the machine template.
3. Instance type determines hardware resources.
4. EBS is persistent block storage.
5. Instance Store is temporary storage.
6. User Data automates initial server setup.
7. IAM Role gives EC2 temporary AWS credentials.
8. VPC is the logically isolated network.
9. Subnet is an IP range within a VPC and belongs to one AZ.
10. ENI is the virtual network card.
11. Security Group is a stateful firewall associated with ENIs.
12. NACL is a stateless firewall at subnet level.
13. Route Table controls network routing.
14. Internet Gateway enables internet routing for a VPC.
15. NAT Gateway enables outbound internet access from private subnets.
16. Elastic IP is a static public IPv4 address.
17. Automatically assigned public IPv4 can change after stop/start.
18. Stop EC2 does not delete its EBS storage.
19. Termination does not automatically release separately allocated Elastic IPs.
20. VPC, subnet, SG, NACL, route table and IAM resources generally have no direct hourly charge.

---

## Official AWS References

- EC2: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html
- EC2 networking: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-instance-addressing.html
- Elastic IP: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html
- EBS pricing: https://aws.amazon.com/ebs/pricing/
- VPC pricing: https://aws.amazon.com/vpc/pricing/
- NAT Gateway pricing: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html