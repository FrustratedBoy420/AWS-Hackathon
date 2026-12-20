# Miraaz on AWS

**DevOps runbook · Single-household pilot.** Choose the deployment by what the visitor needs. The two stacks are independent. Neither stack creates a public recipe API.

| Audience | Deploy | What works |
|---|---|---|
| One trusted household or demo operator | [Private EC2 pilot](#private-ec2-pilot) | Recording, transcription, corrections, saved recipes, covers and PDF export. Requires an authorized Session Manager tunnel on the operator’s computer. |
| Anyone with a phone browser | [Public phone demo](#public-phone-demo) | One static HTTPS page with sample dishes and cooking mode. No login, uploads or server storage. Changes reset on reload. |

**Before provisioning**, confirm the AWS account, Region, data residency, budget, retention period, responsible operator and teardown date. Both paths can incur charges. Use short-lived operator credentials. Never put credentials, transcripts, recordings or cookbook data in Git, stack parameters or tickets.

**Release status.** The local model trial ran on Linux. AWS provisioning, performance on EC2 and live audio on the target device require verification. The three-second response goal remains open. The synthetic Hindi stress test left five phrases for review. Keep the incomplete-recipe warning visible. Record the results in the [acceptance checklist](#acceptance-checklist).

## Private EC2 pilot

~~~text
Operator browser → http://127.0.0.1:8765 → encrypted Session Manager tunnel
   → EC2 loopback:8765 → one Miraaz process (FastAPI, Whisper, Strands)
                       → llama.cpp on loopback:8787 (Qwen)
                       → /srv/miraaz/data on encrypted EBS (SQLite, covers, optional clips)
~~~

One process owns one cookbook. The initial browser page issues a local cookie. Anyone who can access the service can read and change the same book. The browser boundary checks the loopback Host and HTTP Origin for requests and WebSockets. Keep both ports private. Do not rewrite these headers, disable the guard, add a public ALB or scale out workers. Strands runs on the instance. No Bedrock, Transcribe or model API credentials are required.

### 1. Prepare the account and build host

- Use a private IPv4 subnet in an existing VPC with DNS and approved outbound HTTPS. The supplied [private.yaml](private.yaml) creates a security group with no inbound rules and TCP 443 egress. Apply destination restrictions through your network controls. For a connected install, provide NAT or equivalent access to SSM, S3, PyPI and its file hosts, GitHub release assets, Hugging Face and its download redirects.
- An isolated subnet needs private DNS, SSM and ssmmessages interface endpoints accepting HTTPS from the host, ec2messages where required, S3 access and a staged dependency bundle. See [SSM networking](https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html).
- Supply an approved x86-64, EBS-backed systemd AMI. Use Debian 13 or equivalent with Python 3.13 and venv, glibc, libgomp, CA certificates, curl, unzip, ext4 tools, NVMe device links, AWS CLI v2 and a running current SSM Agent. Root image size must be at most 40 GiB. Use a dedicated host. The default m7i.xlarge (4 vCPU, 16 GiB) is a starting estimate. Benchmark before committing to capacity.
- Supply an existing EC2 instance profile with SSM managed-node permissions (e.g. AmazonSSMManagedInstanceCore) and s3:GetObject only for the approved private release prefix. Allow kms:Decrypt on the artifact key if using SSE-KMS. Keep S3 Block Public Access enabled. Use an encrypted, versioned bucket with immutable release keys. The template expects this bucket and the instance profile to exist already.
- Separate the deployer (stack lifecycle, EC2, restricted iam:PassRole and artifact upload) from the operator. Restrict Session Manager to the pilot instance and trusted operators. Install the Session Manager plugin on each operator workstation. The standard forwarding document allows other target ports too. For a delegated viewer use a reviewed document restricted to port 8765 and deny shell, Run Command and arbitrary forwarding. Use [Session Manager IAM guidance](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-getting-started-restrict-access.html).
- On the release workstation use Bash, Git, Python 3.13, AWS CLI v2, the [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html) and cfn-lint. Start in the reviewed repository checkout. Replace the uppercase example values below. Keep the initial shell for later operator commands.

~~~bash
set -euo pipefail
export AWS_PROFILE=APPROVED_PROFILE AWS_REGION=APPROVED_REGION
aws sts get-caller-identity
STACK=miraaz-pilot
AMI=APPROVED_AMI
VPC=APPROVED_VPC
SUBNET=PRIVATE_SUBNET
PROFILE=EC2_INSTANCE_PROFILE_NAME
RELEASE_BUCKET=PRIVATE_RELEASE_BUCKET
REV=$(git rev-parse HEAD)
test -z "$(git status --porcelain)"
OUT=$(mktemp -d)
python3.13 scripts/package_release.py --cloud "$OUT/miraaz.zip"
unzip -tq "$OUT/miraaz.zip"
sha256sum "$OUT/miraaz.zip"
aws s3 cp "$OUT/miraaz.zip" "s3://$RELEASE_BUCKET/miraaz/$REV/miraaz.zip"
echo "$REV"
~~~

Record the full commit and checksum in the trusted release record. The packager reads committed files only. The cloud flag selects cloud consent and storage notices even over localhost. Models, Python dependencies and cookbook data are excluded.

### 2. Provision the instance

~~~bash
ROOT_DEVICE=$(aws ec2 describe-images --image-ids "$AMI" \
  --query 'Images[0].RootDeviceName' --output text)
cfn-lint deploy/aws/private.yaml
aws cloudformation deploy --stack-name "$STACK" \
  --template-file deploy/aws/private.yaml \
  --parameter-overrides VpcId="$VPC" SubnetId="$SUBNET" ImageId="$AMI" \
    RootDevice="$ROOT_DEVICE" ProfileName="$PROFILE"
stack_output() {
  aws cloudformation describe-stacks --stack-name "$1" \
    --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue | [0]" --output text
}
HOST=$(stack_output "$STACK" InstanceId)
VOLUME=$(stack_output "$STACK" DataVolumeId)
echo "$HOST $VOLUME"
aws ec2 wait instance-status-ok --instance-ids "$HOST"
aws ssm describe-instance-information --filters "Key=InstanceIds,Values=$HOST" \
  --query 'InstanceInformationList[].PingStatus'
~~~

Wait for `Online`. If missing, check the agent, role, DNS and outbound paths. Stack completion provisions the host and attaches the disk. Application setup follows. Start a shell with `aws ssm start-session --target "$HOST"`. On the instance use `sudo -i` then Bash. The remaining setup blocks through step 4 run on EC2.

### 3. Mount the cookbook disk

The stack creates an encrypted 40 GiB root volume for releases and a separate encrypted 20 GiB gp3 volume for data. The data volume is retained on stack removal or replacement. On Nitro, match the **DataVolumeId** to the NVMe serial. Never guess the disk by enumeration order.

~~~bash
set -euo pipefail
VOLUME=REPLACE_WITH_DATA_VOLUME_ID
DISK="/dev/disk/by-id/nvme-Amazon_Elastic_Block_Store_${VOLUME//-/}"
test -b "$DISK"
lsblk -o NAME,SIZE,SERIAL,FSTYPE,MOUNTPOINTS
wipefs --no-act "$DISK"
~~~

**First deployment only.** After independently confirming the matching new, blank, unmounted data volume, initialize it once with `mkfs.ext4 "$DISK"`. Skip formatting for restores and existing volumes. If any signatures, partitions or mounts appear unexpectedly, stop.

~~~bash
test "$(blkid -s TYPE -o value "$DISK")" = ext4
UUID=$(blkid -s UUID -o value "$DISK")
test -n "$UUID"
mkdir -p /srv/miraaz
if ! findmnt --fstab --mountpoint /srv/miraaz >/dev/null; then
  printf 'UUID=%s /srv/miraaz ext4 defaults,nofail,nodev,nosuid 0 2\n' "$UUID" >> /etc/fstab
  systemctl daemon-reload
fi
mountpoint -q /srv/miraaz || mount /srv/miraaz
test "$(findmnt -n -o UUID --mountpoint /srv/miraaz)" = "$UUID"
id miraaz >/dev/null 2>&1 || useradd --system --user-group --home-dir /srv/miraaz/home \
  --shell /usr/sbin/nologin miraaz
install -d -m 0700 -o miraaz -g miraaz /srv/miraaz/{home,data}
install -d -m 0755 /opt/miraaz /opt/miraaz/releases
~~~

On restore verify numeric ownership throughout the restored tree before starting. Correct any UID or GID mismatch for the dedicated account. The service refuses to start if the volume is absent. Never start a second writer on a restored or shared cookbook.

### 4. Stage, check and start

Use the values from step 1. If the host has no external package access, read the offline alternative below **before** running the installer. For an upgrade follow the [maintenance procedure](#maintenance-and-recovery) before running this block. The launcher needs both default ports free.

~~~bash
set -euo pipefail
export AWS_REGION=APPROVED_REGION
RELEASE_BUCKET=PRIVATE_RELEASE_BUCKET
REV=FULL_COMMIT_HASH
SHA=TRUSTED_ZIP_SHA256
[[ "$REV" =~ ^[0-9a-f]{40}$ && "$SHA" =~ ^[0-9a-f]{64}$ ]]
BASE=/opt/miraaz/releases/$REV
test ! -e "$BASE"
install -d -m 0755 "$BASE"
aws s3 cp "s3://$RELEASE_BUCKET/miraaz/$REV/miraaz.zip" "$BASE/miraaz.zip"
printf '%s  %s\n' "$SHA" "$BASE/miraaz.zip" | sha256sum --check
unzip -q "$BASE/miraaz.zip" -d "$BASE"
cd "$BASE/Miraaz"
grep -q 'data-cloud-storage="true"' web/index.html
chown -R miraaz:miraaz "$BASE/Miraaz"
sudo -u miraaz -H python3.13 deploy/install.py --mode full --check --data /srv/miraaz/data
sudo -u miraaz -H python3.13 deploy/install.py --check-assets
~~~

The installer prepares dependencies and about 3.25 GB of model and runtime files. It checks both weight digests and the runtime archive. Small Whisper metadata files use pinned revision and size checks. Expect full mode, pinned speech, agent correction, three steps and three PDFs. Stop on failure. The second command inspects installed assets without inference.

**Offline alternative.** Before the installer line, stage the complete `models/` tree, `tools/downloads/` and matching Python 3.13 x86-64 Linux wheels via your private artifact pipeline. Use `python3.13 scripts/fetch_models.py llama qwen whisper` and `python3.13 -m pip download --only-binary=:all: -d wheels -r requirements.txt -c deploy/constraints.txt` on a connected matching build host. Verify the bundle checksum and place wheels in a readable `/opt/wheels`. Replace the installer line with the following command, then run the same asset check.

~~~bash
sudo -u miraaz -H env PIP_NO_INDEX=1 PIP_FIND_LINKS=/opt/wheels \
  UV_NO_INDEX=1 UV_FIND_LINKS=/opt/wheels UV_OFFLINE=1 \
  python3.13 deploy/install.py --mode full --check --data /srv/miraaz/data
~~~

Install the service from the **trusted release**. Use the verified ZIP again for the privileged unit file. The application runs as the dedicated account. Release files become read-only to that account.

~~~bash
cd "$BASE/Miraaz"
chown -R root:root "$BASE/Miraaz"
chmod -R a+rX,go-w "$BASE/Miraaz"
unzip -p "$BASE/miraaz.zip" Miraaz/deploy/aws/miraaz-aws.service > "$BASE/unit"
install -m 0644 "$BASE/unit" /etc/systemd/system/miraaz-aws.service
ln -sfn "$BASE/Miraaz" /opt/miraaz/current
systemd-analyze verify /etc/systemd/system/miraaz-aws.service
systemctl daemon-reload
systemctl enable --now miraaz-aws.service
for attempt in {1..120}; do
  code=$(curl --max-time 3 -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8765/readyz || true)
  if [ "$code" = 204 ]; then break; fi
  sleep 5
done
test "$code" = 204
ss -ltn | grep -E ':(8765|8787) '
~~~

Require both listeners on 127.0.0.1. A 204 confirms database and model readiness. A 503 or connection refusal during cold start can be transient. Inspect `journalctl -u miraaz-aws.service -n 60` locally if the wait expires. Keep raw logs private.

### 5. Connect from the operator workstation

End the administrative shell. In the original workstation shell run the following command and leave it open.

~~~bash
aws ssm start-session --target "$HOST" \
  --document-name AWS-StartPortForwardingSession \
  --parameters '{"portNumber":["8765"],"localPortNumber":["8765"]}'
~~~

Open **http://127.0.0.1:8765/** in a separate browser profile on that computer. The browser connects to its own loopback address. Session Manager encrypts the remote leg. A phone cannot use the laptop’s localhost link. If the local port is busy, change only localPortNumber and the browser URL. Close the session after the demonstration.

## Acceptance checklist

Record the commit, artifact digest, Region, instance type, operator, date, warm-up time, correction latency, result and any blocker in the private deployment ticket. Use synthetic data first.

- [ ] Run `curl -i http://127.0.0.1:8765/readyz` through the tunnel. Expect 204 and no body. Check the cloud storage notice in English, Hindi and Urdu before accepting audio.
- [ ] Select **Try the sample**. This is text replay. Check the Strands decision and correction history. Ghee changes from 2 to 2½ chamach, carrots stay unchanged, the cue appears before milk and the milk amount stays unspecified.
- [ ] Save, reopen and export a PDF in each language. Verify a written copy and a sample cover. Restart the service with no active capture, reconnect, refresh the page and confirm the saved data returns.
- [ ] Test the microphone and a permitted import separately. Check pause, resume, playback when explicitly retained, uncertain phrase review and deletion. Compare quantities to the source. Record actual latency and misses. Passing the startup check alone cannot establish speech accuracy.
- [ ] Confirm the encrypted volume survives a reboot and rehearse restoring a snapshot on a separate isolated host before admitting private data. Remove test copies and test exports.
- [ ] Confirm there is no public app or model listener. Record the private pilot and public demo as separate approvals. If a check fails, keep that path out of service until reviewed.

The app stores readable data on the encrypted disk. EBS encryption protects the volume at rest. Host administrators and authorized users can still read the cookbook. A tunnel moves audio and images to AWS. Get permission covering that transfer, retention and backups. Deleting a recipe leaves previous snapshots and downloaded PDFs intact.

## Maintenance and recovery

**Observe.** Monitor EC2 status checks, CPU and EBS health. Add guest disk usage, memory, service restarts and a localhost 204 probe via your approved monitoring agent. Alert on sustained readiness failures after warm-up or low free disk space. Keep request bodies, cookies, transcripts and model outputs out of telemetry. The template does not install monitoring or schedule backups.

| Symptom | Operator action |
|---|---|
| Startup never reaches 204 | Inspect the unit and journal. Confirm the expected EBS UUID is mounted, enough RAM is available and the release has the cloud marker. Check `python3.13 deploy/install.py --check-assets` from the release directory. |
| Checksum mismatch or HTTP 403 on model download | Stop and re-stage the pinned files from a trusted source. Keep verification enabled. |
| Model port busy or storage lock | Check for another launcher. Stop the duplicate through its supervisor. Preserve the lock database and SQLite sidecars. |
| Browser 403, stale tab or dropped WebSocket | Reconnect the tunnel, use the exact loopback URL and reload the root page to refresh the cookie. Check the recipe book for an interrupted draft. |
| Slow imports or held phrases | Review backlog and CPU, time a known recording, and compare with a larger approved host if warranted. Keep human review enabled. |

**Back up before upgrades.** Schedule a maintenance window. Wait for imports and recording to finish, block new operator sessions and stop `miraaz-aws.service`. Record `readlink -f /opt/miraaz/current`, run `sync`, leave the data directory and unmount `/srv/miraaz`. If unmount fails, investigate open files. From the operator workstation take an encrypted snapshot of the full data volume, including journal, database and clips.

~~~bash
SNAP=$(aws ec2 create-snapshot --volume-id "$VOLUME" \
  --description "Miraaz stopped cookbook backup" --query SnapshotId --output text)
echo "$SNAP"
aws ec2 wait snapshot-completed --snapshot-ids "$SNAP"
~~~

Keep the snapshot ID and matching application revision together. Restrict access, set retention and preserve access to the encryption key. Remount the expected volume on EC2 before any service restart. For an upgrade, validate the new release against a restored copy first. Repeat step 4 in a fresh revision directory. Retain the previous release and its unit until acceptance. Avoid a stack update that replaces a running instance or mounted disk.

**Restore or roll back.** Stop writes. Preserve the failed deployment for diagnosis under the same retention rules. Repeat step 2 under a **new stack name** with the same Region, adding `RestoreSnapshot="$SNAP"` to the parameter overrides. Use a completed, encrypted snapshot made from this stack’s 20 GiB data volume. Ensure that the deployer and EC2 can use its encryption key. Mount the restored filesystem in step 3 without formatting. Install the matching previous ZIP and unit in step 4. Check ownership and complete acceptance before switching operators to the new instance ID. A rollback can lose changes since the snapshot. Obtain approval for that loss. Never point older code at a newer schema.

**Retire.** Stop the service, take the agreed final backup, unmount the cookbook volume and end sessions. Delete the pilot stack after review with `aws cloudformation delete-stack --stack-name "$STACK"` and check completion. The encrypted data volume is intentionally retained. A failed or replaced stack can also leave a billable volume. Inventory retained volumes, snapshots, release artifacts, logs, NAT gateways and endpoints. Remove only approved resources after retention expires. Stopping compute alone leaves storage and networking charges.

## Public phone demo

Use [demo.yaml](demo.yaml) in a separate stack. The deployer needs permission to manage the stack, its S3 bucket and policy, and the CloudFront distribution, origin access control and invalidations. It serves only a reviewed, self-contained sample page through CloudFront over HTTPS. S3 public access stays blocked. CloudFront Origin Access Control grants this distribution read access to the single object. The page contains public kitchen photos. It has no connection to the EC2 instance.

Run from the checkout in a workstation shell with the approved AWS profile and Region. The demo comes from the pinned `miraaz-demo` commit. The main checkout’s `site/` is a portfolio and `web/` needs the private API. Keep both out of this bucket.

~~~bash
set -euo pipefail
: "${AWS_PROFILE:?Select the approved profile}" "${AWS_REGION:?Select the approved region}"
aws sts get-caller-identity
DEMO=miraaz-public-samples
PAGE=$(mktemp -d)/index.html
git fetch origin refs/heads/miraaz-demo
git show a0e513886f3f34924ede43b27156411d197707c5:index.html > "$PAGE"
printf '%s  %s\n' 814a208975cdf22daad2e851a85823feaf94332e277270f56cd305069e0f4d81 "$PAGE" | sha256sum --check
cfn-lint deploy/aws/demo.yaml
aws cloudformation deploy --stack-name "$DEMO" --template-file deploy/aws/demo.yaml
demo_output() {
  aws cloudformation describe-stacks --stack-name "$DEMO" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text
}
BUCKET=$(demo_output SampleBucket)
DIST=$(demo_output DistributionId)
URL=$(demo_output DemoUrl)
aws s3 cp "$PAGE" "s3://$BUCKET/index.html" \
  --content-type 'text/html; charset=utf-8' --cache-control 'public,max-age=300'
aws cloudfront wait distribution-deployed --id "$DIST"
curl -fsS "$URL" | cmp - "$PAGE"
echo "$URL"
~~~

Open the URL on a signed-out phone. Check Palak chicken, cooking mode, language switching and reset on reload. Confirm private uploads and recipe APIs are unavailable. For updates upload only reviewed HTML, invalidate both `/` and `/index.html` with `aws cloudfront create-invalidation --distribution-id "$DIST" --paths '/' '/index.html'` and repeat the content check after propagation. Roll back by republishing the previously approved page and invalidating both paths.

To retire the demo, remove only `s3://$BUCKET/index.html`, invalidate the cached paths and delete the demo stack after confirming the bucket is empty. Copies already downloaded cannot be recalled.

### If a public full app is required

This release has no per-user ownership boundary or anonymous upload isolation. A public full-service launch needs a separate application change. Define identity or isolated temporary sessions, enforce ownership for every HTTP and WebSocket operation, add upload limits per user, rate limits and retention controls, and implement a trusted HTTPS origin policy. Prove user isolation, deletion and recovery under load before routing public traffic to it.
