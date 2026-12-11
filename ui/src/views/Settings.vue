<!--
  Copyright (C) 2026 tebbi
  SPDX-License-Identifier: GPL-3.0-or-later
-->
<template>
  <cv-grid fullWidth>
    <cv-row>
      <cv-column class="page-title"
        ><h2>{{ $t("settings.title") }}</h2></cv-column
      >
    </cv-row>
    <cv-row v-if="error.getConfiguration">
      <cv-column>
        <NsInlineNotification
          kind="error"
          :title="$t('action.get-configuration')"
          :description="error.getConfiguration"
          :showCloseButton="false"
        />
      </cv-column>
    </cv-row>

    <!-- Engine state + how to pair -->
    <cv-row>
      <cv-column>
        <cv-tile light>
          <NsInlineNotification
            v-if="!loading.getConfiguration"
            :kind="container_running ? 'success' : 'info'"
            :title="
              container_running
                ? $t('settings.engine_running')
                : $t('settings.engine_stopped')
            "
            :showCloseButton="false"
            class="info-tile"
          />
          <h4 class="section-first">{{ $t("settings.pairing_title") }}</h4>
          <ol class="steps">
            <li>{{ $t("settings.pairing_step1") }}</li>
            <li>{{ $t("settings.pairing_step2") }}</li>
            <li>{{ $t("settings.pairing_step3") }}</li>
          </ol>
          <NsInlineNotification
            kind="warning"
            :title="$t('settings.wifi_warn_title')"
            :description="$t('settings.wifi_warn')"
            :showCloseButton="false"
            class="info-tile"
          />
        </cv-tile>
      </cv-column>
    </cv-row>

    <!-- Global options -->
    <cv-row>
      <cv-column>
        <cv-tile light>
          <h4 class="section-first">{{ $t("settings.options_title") }}</h4>
          <cv-form @submit.prevent="saveOptions">
            <cv-number-input
              :label="$t('settings.retention')"
              v-model="retention"
              :min="1"
              :max="100"
              :helper-text="$t('settings.retention_helper')"
              :disabled="busy"
              class="field"
            ></cv-number-input>
            <cv-toggle
              value="includeBackups"
              :label="$t('settings.include_backups')"
              v-model="include_backups"
              :disabled="busy"
              class="field"
            >
              <template slot="text-left">{{ $t("settings.off") }}</template>
              <template slot="text-right">{{ $t("settings.on") }}</template>
            </cv-toggle>
            <div class="bx--form__helper-text">
              {{ $t("settings.include_backups_helper") }}
            </div>
            <cv-toggle
              value="autobackup"
              :label="$t('settings.autobackup')"
              v-model="autobackup_enabled"
              :disabled="busy"
              class="field"
            >
              <template slot="text-left">{{ $t("settings.off") }}</template>
              <template slot="text-right">{{ $t("settings.on") }}</template>
            </cv-toggle>
            <cv-number-input
              v-if="autobackup_enabled"
              :label="$t('settings.autobackup_interval')"
              v-model="autobackup_interval_hours"
              :min="1"
              :max="720"
              :helper-text="$t('settings.autobackup_interval_helper')"
              :disabled="busy"
              class="field"
            ></cv-number-input>
            <div class="bx--form__helper-text">
              {{ $t("settings.autobackup_helper") }}
            </div>
            <template v-if="autobackup_enabled">
              <cv-toggle
                value="autobackupRequirePower"
                :label="$t('settings.autobackup_require_power')"
                v-model="autobackup_require_power"
                :disabled="busy"
                class="field"
              >
                <template slot="text-left">{{ $t("settings.off") }}</template>
                <template slot="text-right">{{ $t("settings.on") }}</template>
              </cv-toggle>
              <div class="bx--form__helper-text">
                {{ $t("settings.autobackup_require_power_helper") }}
              </div>
              <cv-text-input
                :label="$t('settings.notify_mail_to')"
                v-model.trim="notify_mail_to"
                :placeholder="$t('settings.notify_mail_to_placeholder')"
                :helper-text="$t('settings.notify_mail_to_helper')"
                :disabled="busy"
                class="field"
              ></cv-text-input>
              <cv-toggle
                value="notifyOwners"
                :label="$t('settings.notify_owners')"
                v-model="notify_owners"
                :disabled="busy"
                class="field"
              >
                <template slot="text-left">{{ $t("settings.off") }}</template>
                <template slot="text-right">{{ $t("settings.on") }}</template>
              </cv-toggle>
              <div class="bx--form__helper-text">
                {{ $t("settings.notify_owners_helper") }}
              </div>
              <cv-number-input
                v-if="notify_mail_to || notify_owners"
                :label="$t('settings.notify_overdue_days')"
                v-model="notify_overdue_days"
                :min="1"
                :max="365"
                :disabled="busy"
                class="field"
              ></cv-number-input>
            </template>
            <NsButton
              kind="primary"
              :icon="Save20"
              :loading="loading.configureModule"
              :disabled="busy"
              class="field"
              >{{ $t("settings.save") }}</NsButton
            >
          </cv-form>
        </cv-tile>
      </cv-column>
    </cv-row>

    <!-- Self-service portal + directory login -->
    <cv-row>
      <cv-column>
        <cv-tile light>
          <h4 class="section-first">{{ $t("settings.ss_title") }}</h4>
          <p class="bx--form__helper-text">{{ $t("settings.ss_help") }}</p>
          <NsInlineNotification
            v-if="ss.host && !loading.getConfiguration"
            :kind="web_running ? 'success' : 'info'"
            :title="
              web_running
                ? $t('settings.ss_running')
                : $t('settings.ss_stopped')
            "
            :description="
              selfserviceUrl
                ? $t('settings.ss_url_label') + ': ' + selfserviceUrl
                : ''
            "
            :showCloseButton="false"
            class="info-tile"
          />
          <cv-form @submit.prevent="saveSelfService">
            <cv-text-input
              :label="$t('settings.ss_host')"
              v-model.trim="ss.host"
              :placeholder="$t('settings.ss_host_placeholder')"
              :helper-text="$t('settings.ss_host_helper')"
              :disabled="ssBusy"
              class="field"
            ></cv-text-input>
            <cv-text-input
              :label="$t('settings.ss_path')"
              v-model.trim="ss.path"
              :placeholder="$t('settings.ss_path_placeholder')"
              :helper-text="$t('settings.ss_path_helper')"
              :disabled="ssBusy"
              class="field"
            ></cv-text-input>
            <cv-toggle
              value="letsEncrypt"
              :label="$t('settings.ss_lets_encrypt')"
              v-model="ss.lets_encrypt"
              :disabled="ssBusy"
              class="field"
            >
              <template slot="text-left">{{ $t("settings.off") }}</template>
              <template slot="text-right">{{ $t("settings.on") }}</template>
            </cv-toggle>
            <cv-toggle
              value="ssRestore"
              :label="$t('settings.ss_restore')"
              v-model="ss.restore"
              :disabled="ssBusy"
              class="field"
            >
              <template slot="text-left">{{ $t("settings.off") }}</template>
              <template slot="text-right">{{ $t("settings.on") }}</template>
            </cv-toggle>
            <div class="bx--form__helper-text">
              {{ $t("settings.ss_restore_helper") }}
            </div>

            <h5 class="section">{{ $t("settings.ldap_title") }}</h5>
            <cv-toggle
              value="ldapEnabled"
              :label="$t('settings.ldap_enabled')"
              v-model="ss.ldap_enabled"
              :disabled="ssBusy"
              class="field"
            >
              <template slot="text-left">{{ $t("settings.off") }}</template>
              <template slot="text-right">{{ $t("settings.on") }}</template>
            </cv-toggle>
            <div class="bx--form__helper-text">
              {{ $t("settings.ldap_enabled_helper") }}
            </div>
            <template v-if="ss.ldap_enabled">
              <LdapLogin
                v-model="ldap"
                :userDomains="user_domains"
                :bindPasswordSet="ldap_bind_password_set"
                :errors="ldapErrors"
                :disabled="ssBusy"
                ref="ldap"
              />
            </template>
            <NsInlineNotification
              v-if="error.selfService"
              kind="error"
              :title="$t('action.configure-module')"
              :description="error.selfService"
              :showCloseButton="false"
              class="info-tile"
            />
            <NsButton
              kind="primary"
              :icon="Save20"
              :loading="loading.selfService"
              :disabled="ssBusy"
              class="field"
              >{{ $t("settings.ss_save") }}</NsButton
            >
          </cv-form>
        </cv-tile>
      </cv-column>
    </cv-row>

    <!-- Add / update a device -->
    <cv-row>
      <cv-column>
        <cv-tile light>
          <h4 class="section-first">{{ $t("settings.add_title") }}</h4>
          <cv-text-input
            :label="$t('settings.device_name')"
            v-model.trim="upload.name"
            :placeholder="$t('settings.device_name_placeholder')"
            :disabled="uploadBusy"
            class="field"
          ></cv-text-input>
          <cv-text-input
            :label="$t('settings.device_ip')"
            v-model.trim="upload.ip"
            :placeholder="$t('settings.device_ip_placeholder')"
            :helper-text="$t('settings.device_ip_helper')"
            :disabled="uploadBusy"
            :invalid-message="$t(error.upload_ip)"
            class="field"
          ></cv-text-input>
          <cv-text-input
            type="password"
            :label="$t('settings.enc_password')"
            v-model="upload.encryption_password"
            :helper-text="$t('settings.enc_password_helper')"
            :password-hide-label="$t('settings.hide')"
            :password-show-label="$t('settings.show')"
            :disabled="uploadBusy"
            class="field"
          ></cv-text-input>
          <div class="field">
            <div class="bx--label">{{ $t("settings.pairing_file") }}</div>
            <input
              type="file"
              ref="pairingFile"
              @change="onFileChange"
              :disabled="uploadBusy"
              accept=".plist,.mobiledevicepairing,application/xml,text/xml"
            />
            <div class="bx--form__helper-text">
              {{ $t("settings.pairing_file_helper") }}
            </div>
          </div>
          <NsInlineNotification
            v-if="error.uploadPairing"
            kind="error"
            :title="$t('action.upload-pairing')"
            :description="error.uploadPairing"
            :showCloseButton="false"
            class="info-tile"
          />
          <NsButton
            kind="primary"
            :icon="Upload20"
            :loading="loading.uploadPairing"
            :disabled="uploadBusy || !upload.content"
            @click="uploadPairing"
            >{{ $t("settings.upload") }}</NsButton
          >
        </cv-tile>
      </cv-column>
    </cv-row>

    <!-- Devices -->
    <cv-row>
      <cv-column>
        <cv-tile light>
          <h4 class="section-first">{{ $t("settings.devices_title") }}</h4>
          <NsInlineNotification
            v-if="error.runBackup"
            kind="error"
            :title="$t('action.run-backup')"
            :description="error.runBackup"
            :showCloseButton="false"
            class="info-tile"
          />
          <p v-if="!devices.length" class="bx--form__helper-text">
            {{ $t("settings.no_devices") }}
          </p>
          <table v-else class="devices">
            <thead>
              <tr>
                <th>{{ $t("settings.col_name") }}</th>
                <th>{{ $t("settings.col_ip") }}</th>
                <th>{{ $t("settings.col_pairing") }}</th>
                <th>{{ $t("settings.col_encryption") }}</th>
                <th>{{ $t("settings.col_mode") }}</th>
                <th>{{ $t("settings.col_owner") }}</th>
                <th>{{ $t("settings.col_last_backup") }}</th>
                <th>{{ $t("settings.col_count") }}</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="d in devices" :key="d.udid">
                <td>
                  {{ d.name }}
                  <div class="udid">{{ d.udid }}</div>
                </td>
                <td>{{ d.ip || "—" }}</td>
                <td>
                  <span :class="d.pairing_present ? 'ok' : 'bad'">{{
                    d.pairing_present ? "✓" : "✗"
                  }}</span>
                </td>
                <td>
                  {{ d.encryption || d.encryption_password_set ? "✓" : "—" }}
                </td>
                <td>
                  <select
                    class="mode-select"
                    :value="d.backup_mode || 'full'"
                    :disabled="!!loading.mode"
                    @change="updateMode(d.udid, $event.target.value)"
                  >
                    <option value="full">{{ $t("settings.mode_full") }}</option>
                    <option value="incremental">
                      {{ $t("settings.mode_incremental") }}
                    </option>
                  </select>
                </td>
                <td>
                  <input
                    class="owner-input"
                    type="text"
                    :value="d.owner || ''"
                    :placeholder="$t('settings.owner_placeholder')"
                    :disabled="loading.owner === d.udid"
                    @change="updateOwner(d.udid, $event.target.value)"
                  />
                </td>
                <td>
                  <template v-if="d.running">
                    <NsProgressBar
                      :value="d.progress"
                      :indeterminate="d.run_state === 'waiting'"
                      height="6px"
                      class="run-bar"
                    />
                    <div class="status">{{ runLabel(d) }}</div>
                  </template>
                  <template v-else>
                    <span v-if="d.last_backup">{{
                      formatTime(d.last_backup)
                    }}</span>
                    <span v-else>—</span>
                    <div
                      v-if="d.last_status"
                      class="status"
                      :class="d.last_status === 'ok' ? 'ok' : 'bad'"
                    >
                      {{ d.last_status }}
                    </div>
                    <div
                      v-if="d.last_status === 'failed' && d.last_error"
                      class="status last-error"
                    >
                      {{ d.last_error }}
                    </div>
                    <div
                      v-if="d.needs_attention"
                      class="status bad needs-attention"
                    >
                      {{ $t("settings.needs_attention") }}
                    </div>
                  </template>
                </td>
                <td>
                  {{ d.backup_count }}
                  <div v-if="d.incomplete_count" class="status">
                    {{ $t("settings.unfinished_kept") }}
                  </div>
                </td>
                <td class="actions">
                  <NsButton
                    kind="secondary"
                    size="small"
                    :icon="Backup16"
                    :loading="loading.backup === d.udid"
                    :disabled="
                      !!loading.backup ||
                      d.running ||
                      !container_running ||
                      !d.pairing_present ||
                      !d.ip
                    "
                    @click="runBackup(d.udid)"
                    >{{ $t("settings.backup_now") }}</NsButton
                  >
                  <NsButton
                    kind="tertiary"
                    size="small"
                    :icon="Restore16"
                    :disabled="!!loading.backup || d.running || !d.backup_count"
                    @click="openRestore(d)"
                    >{{ $t("settings.restore") }}</NsButton
                  >
                  <NsButton
                    kind="danger--ghost"
                    size="small"
                    :icon="TrashCan16"
                    :disabled="!!loading.backup || d.running"
                    @click="deleteDevice(d.udid)"
                    >{{ $t("settings.delete") }}</NsButton
                  >
                </td>
              </tr>
            </tbody>
          </table>
        </cv-tile>
      </cv-column>
    </cv-row>

    <!-- Restore modal -->
    <NsModal
      kind="danger"
      size="default"
      :visible="restore.show"
      :isLoading="restore.loading"
      :primaryButtonDisabled="!canRestore || restore.loading"
      @modal-hidden="closeRestore"
      @primary-click="doRestore"
    >
      <template slot="title">{{
        $t("settings.restore_title", { name: restore.sourceName })
      }}</template>
      <template slot="content">
        <NsInlineNotification
          kind="warning"
          :title="$t('settings.restore_warn_title')"
          :description="$t('settings.restore_warn')"
          :showCloseButton="false"
        />
        <div v-if="restore.error" class="field">
          <NsInlineNotification
            kind="error"
            :title="$t('action.restore-backup')"
            :description="restore.error"
            :showCloseButton="false"
          />
        </div>

        <h5 class="section-first">
          {{ $t("settings.restore_pick_snapshot") }}
        </h5>
        <p v-if="restore.loadingSnapshots" class="bx--form__helper-text">
          {{ $t("common.processing") }}
        </p>
        <p v-else-if="!restore.snapshots.length" class="bx--form__helper-text">
          {{ $t("settings.restore_no_snapshots") }}
        </p>
        <cv-radio-group v-else vertical>
          <cv-radio-button
            v-for="s in restore.snapshots"
            :key="s.snapshot"
            :label="snapshotLabel(s)"
            :value="s.snapshot"
            :disabled="s.complete === false"
            v-model="restore.snapshot"
            name="snap"
          />
        </cv-radio-group>

        <h5 class="section">{{ $t("settings.restore_target") }}</h5>
        <cv-radio-group vertical>
          <cv-radio-button
            :label="$t('settings.restore_same', { name: restore.sourceName })"
            value="same"
            v-model="restore.targetChoice"
            name="tgt"
          />
          <cv-radio-button
            :label="$t('settings.restore_other')"
            value="other"
            v-model="restore.targetChoice"
            name="tgt"
            :disabled="!otherDevices.length"
          />
        </cv-radio-group>
        <select
          v-if="restore.targetChoice === 'other'"
          class="mode-select field"
          v-model="restore.targetUdid"
        >
          <option value="">{{ $t("settings.restore_choose_device") }}</option>
          <option v-for="d in otherDevices" :key="d.udid" :value="d.udid">
            {{ d.name }} ({{ d.ip || "—" }})
          </option>
        </select>

        <p class="restore-confirm">{{ $t("settings.restore_confirm_hint") }}</p>
      </template>
      <template slot="secondary-button">{{ $t("settings.cancel") }}</template>
      <template slot="primary-button">{{
        $t("settings.restore_now")
      }}</template>
    </NsModal>
  </cv-grid>
</template>

<script>
import to from "await-to-js";
import { mapState } from "vuex";
import {
  QueryParamService,
  UtilService,
  TaskService,
  IconService,
  PageTitleService,
} from "@nethserver/ns8-ui-lib";
import Upload20 from "@carbon/icons-vue/es/upload/20";
import Backup16 from "@carbon/icons-vue/es/data-backup/16";
import Restore16 from "@carbon/icons-vue/es/mobile--download/16";
import TrashCan16 from "@carbon/icons-vue/es/trash-can/16";
import LdapLogin, {
  LDAP_FIELDS,
  ldapFromConfiguration,
  validateLdap,
} from "@/components/LdapLogin";

export default {
  name: "Settings",
  components: { LdapLogin },
  mixins: [
    TaskService,
    IconService,
    UtilService,
    QueryParamService,
    PageTitleService,
  ],
  pageTitle() {
    return this.$t("settings.title") + " - " + this.appName;
  },
  data() {
    return {
      q: { page: "settings" },
      urlCheckInterval: null,
      progressTimer: null,
      Upload20,
      Backup16,
      Restore16,
      TrashCan16,
      retention: 3,
      include_backups: false,
      autobackup_enabled: false,
      autobackup_interval_hours: 24,
      autobackup_require_power: false,
      notify_mail_to: "",
      notify_owners: false,
      notify_overdue_days: 14,
      container_running: false,
      web_running: false,
      selfserviceUrl: "",
      ss: {
        host: "",
        path: "",
        lets_encrypt: false,
        restore: true,
        ldap_enabled: false,
      },
      ldap: ldapFromConfiguration({}),
      ldap_bind_password_set: false,
      user_domains: [],
      ldapErrors: {},
      devices: [],
      upload: {
        name: "",
        ip: "",
        encryption_password: "",
        content: "",
        filename: "",
      },
      restore: {
        show: false,
        sourceUdid: "",
        sourceName: "",
        snapshots: [],
        loadingSnapshots: false,
        snapshot: "",
        targetChoice: "same",
        targetUdid: "",
        loading: false,
        error: "",
      },
      loading: {
        getConfiguration: false,
        configureModule: false,
        selfService: false,
        uploadPairing: false,
        backup: "",
        mode: "",
        owner: "",
      },
      error: {
        getConfiguration: "",
        configureModule: "",
        selfService: "",
        uploadPairing: "",
        runBackup: "",
        upload_ip: "",
      },
    };
  },
  computed: {
    ...mapState(["instanceName", "core", "appName"]),
    busy() {
      return this.loading.getConfiguration || this.loading.configureModule;
    },
    uploadBusy() {
      return this.loading.uploadPairing;
    },
    ssBusy() {
      return this.loading.getConfiguration || this.loading.selfService;
    },
    otherDevices() {
      return this.devices.filter((d) => d.udid !== this.restore.sourceUdid);
    },
    canRestore() {
      if (!this.restore.snapshot) return false;
      if (this.restore.targetChoice === "other")
        return !!this.restore.targetUdid;
      return true;
    },
  },
  beforeRouteEnter(to, from, next) {
    next((vm) => {
      vm.watchQueryData(vm);
      vm.urlCheckInterval = vm.initUrlBindingForApp(vm, vm.q.page);
    });
  },
  beforeRouteLeave(to, from, next) {
    clearInterval(this.urlCheckInterval);
    clearTimeout(this.progressTimer);
    next();
  },
  created() {
    this.getConfiguration();
  },
  beforeDestroy() {
    clearTimeout(this.progressTimer);
  },
  methods: {
    formatTime(epoch) {
      if (!epoch) return "—";
      try {
        return new Date(epoch * 1000).toLocaleString();
      } catch (e) {
        return String(epoch);
      }
    },
    snapshotLabel(s) {
      const size = s.size_mb ? ` — ${(s.size_mb / 1024).toFixed(1)} GB` : "";
      const unfinished =
        s.complete === false
          ? ` — ${this.$t("settings.snapshot_unfinished")}`
          : "";
      return s.snapshot + size + unfinished;
    },
    runLabel(d) {
      if (d.run_state === "waiting") {
        return this.$t("settings.run_waiting", {
          n: Math.min(d.attempt + 1, d.attempts || d.attempt + 1),
          m: d.attempts || "?",
        });
      }
      const key =
        d.run_state === "restoring"
          ? "settings.run_restoring"
          : "settings.run_backing_up";
      let text = this.$t(key, { pct: d.progress });
      if (d.attempt > 1 && d.attempts) {
        text +=
          " (" +
          this.$t("settings.run_attempt", { n: d.attempt, m: d.attempts }) +
          ")";
      }
      return text;
    },
    scheduleProgressPoll() {
      // While a backup or restore runs (started here, in the portal or by the
      // timer) re-read the state every few seconds so the percentage moves.
      clearTimeout(this.progressTimer);
      if (this.devices.some((d) => d.running) || this.loading.backup) {
        this.progressTimer = setTimeout(
          () => this.getConfiguration(true),
          10000
        );
      }
    },
    onFileChange(ev) {
      const file = ev.target.files && ev.target.files[0];
      if (!file) {
        this.upload.content = "";
        this.upload.filename = "";
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        // reader.result is a data URL "data:...;base64,XXXX"
        const comma = String(reader.result).indexOf(",");
        this.upload.content =
          comma >= 0 ? String(reader.result).slice(comma + 1) : "";
        this.upload.filename = file.name;
        if (!this.upload.name)
          this.upload.name = file.name.replace(
            /\.(plist|mobiledevicepairing)$/i,
            ""
          );
      };
      reader.readAsDataURL(file);
    },
    async getConfiguration(quiet = false) {
      // quiet = background refresh of the progress: no loading state, the form stays usable
      if (!quiet) {
        this.loading.getConfiguration = true;
        this.error.getConfiguration = "";
      }
      const taskAction = "get-configuration";
      const eventId = this.getUuid();
      if (quiet) {
        // only the device list: a form the admin is editing must not be reset
        this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () =>
          this.scheduleProgressPoll()
        );
        this.core.$root.$once(
          `${taskAction}-completed-${eventId}`,
          (ctx, res) => {
            this.devices = (res.output && res.output.devices) || this.devices;
            this.scheduleProgressPoll();
          }
        );
      } else {
        this.core.$root.$once(
          `${taskAction}-aborted-${eventId}`,
          this.getConfigurationAborted
        );
        this.core.$root.$once(
          `${taskAction}-completed-${eventId}`,
          this.getConfigurationCompleted
        );
      }
      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          extra: {
            title: this.$t("action." + taskAction),
            isNotificationHidden: true,
            eventId,
          },
        })
      );
      const err = res[0];
      if (err && !quiet) {
        this.error.getConfiguration = this.getErrorMessage(err);
        this.loading.getConfiguration = false;
      }
    },
    getConfigurationAborted(taskResult, taskContext) {
      console.error(`${taskContext.action} aborted`, taskResult);
      this.error.getConfiguration = this.$t("error.generic_error");
      this.loading.getConfiguration = false;
    },
    getConfigurationCompleted(taskContext, taskResult) {
      this.loading.getConfiguration = false;
      const c = taskResult.output;
      this.retention = c.retention || 3;
      this.include_backups = !!c.include_backups;
      this.autobackup_enabled = !!c.autobackup_enabled;
      this.autobackup_interval_hours = c.autobackup_interval_hours || 24;
      this.autobackup_require_power = !!c.autobackup_require_power;
      this.notify_mail_to = c.notify_mail_to || "";
      this.notify_owners = !!c.notify_owners;
      this.notify_overdue_days = c.notify_overdue_days || 14;
      this.container_running = !!c.container_running;
      this.web_running = !!c.web_running;
      this.selfserviceUrl = c.selfservice_url || "";
      this.ss = {
        host: c.selfservice_host || "",
        path: c.selfservice_path || "",
        lets_encrypt: !!c.lets_encrypt,
        restore: c.selfservice_restore !== false,
        ldap_enabled: !!c.ldap_enabled,
      };
      this.user_domains = c.user_domains || [];
      this.ldap = ldapFromConfiguration(c);
      this.ldap_bind_password_set = !!c.ldap_bind_password_set;
      this.devices = c.devices || [];
      this.scheduleProgressPoll();
    },
    async saveSelfService() {
      this.error.selfService = "";
      this.ldapErrors = {};
      if (this.ss.ldap_enabled) {
        const ldapErrors = validateLdap(this.ldap, this.ldap_bind_password_set);
        if (ldapErrors.length) {
          for (const [field, msg] of ldapErrors)
            this.$set(this.ldapErrors, field, msg);
          this.$refs.ldap.focus(ldapErrors[0][0]);
          return;
        }
      }
      this.loading.selfService = true;
      const taskAction = "configure-module";
      const eventId = this.getUuid();
      const data = {
        retention: Number(this.retention),
        include_backups: this.include_backups,
        selfservice_host: this.ss.host,
        selfservice_path: this.ss.path,
        lets_encrypt: this.ss.lets_encrypt,
        selfservice_restore: this.ss.restore,
        ldap_enabled: this.ss.ldap_enabled,
        // the bind password is sent empty unless a new one was typed: empty keeps the stored one
        ...this.ldap,
      };
      this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () => {
        this.loading.selfService = false;
        this.error.selfService = this.$t("error.generic_error");
      });
      this.core.$root.$once(
        `${taskAction}-validation-failed-${eventId}`,
        (validationErrors) => {
          this.loading.selfService = false;
          let shown = false;
          for (const e of validationErrors || []) {
            if (LDAP_FIELDS.includes(e.field)) {
              this.$set(this.ldapErrors, e.field, "ldap_login." + e.error);
              if (!shown) this.$refs.ldap.focus(e.field);
              shown = true;
            }
          }
          if (!shown) this.error.selfService = this.$t("error.generic_error");
        }
      );
      this.core.$root.$once(`${taskAction}-completed-${eventId}`, () => {
        this.loading.selfService = false;
        this.getConfiguration();
      });
      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data,
          extra: {
            title: this.$t("settings.configure_instance", {
              instance: this.instanceName,
            }),
            description: this.$t("common.processing"),
            eventId,
          },
        })
      );
      if (res[0]) {
        this.error.selfService = this.getErrorMessage(res[0]);
        this.loading.selfService = false;
      }
    },
    async saveOptions() {
      this.loading.configureModule = true;
      const taskAction = "configure-module";
      const eventId = this.getUuid();
      this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () => {
        this.loading.configureModule = false;
      });
      this.core.$root.$once(`${taskAction}-completed-${eventId}`, () => {
        this.loading.configureModule = false;
        this.getConfiguration();
      });
      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: {
            retention: Number(this.retention),
            include_backups: this.include_backups,
            autobackup_enabled: this.autobackup_enabled,
            autobackup_interval_hours: Number(this.autobackup_interval_hours),
            autobackup_require_power: this.autobackup_require_power,
            notify_mail_to: this.notify_mail_to,
            notify_owners: this.notify_owners,
            notify_overdue_days: Number(this.notify_overdue_days),
          },
          extra: {
            title: this.$t("settings.configure_instance", {
              instance: this.instanceName,
            }),
            description: this.$t("common.processing"),
            eventId,
          },
        })
      );
      if (res[0]) {
        this.error.configureModule = this.getErrorMessage(res[0]);
        this.loading.configureModule = false;
      }
    },
    async updateMode(udid, mode) {
      this.loading.mode = udid;
      const taskAction = "update-device";
      const eventId = this.getUuid();
      this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () => {
        this.loading.mode = "";
        this.getConfiguration();
      });
      this.core.$root.$once(`${taskAction}-completed-${eventId}`, () => {
        this.loading.mode = "";
        this.getConfiguration();
      });
      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: { udid, backup_mode: mode },
          extra: {
            title: this.$t("action.update-device"),
            description: this.$t("common.processing"),
            eventId,
            isNotificationHidden: true,
          },
        })
      );
      if (res[0]) {
        this.loading.mode = "";
        this.getConfiguration();
      }
    },
    async updateOwner(udid, owner) {
      this.loading.owner = udid;
      const taskAction = "update-device";
      const eventId = this.getUuid();
      this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () => {
        this.loading.owner = "";
        this.getConfiguration();
      });
      this.core.$root.$once(`${taskAction}-completed-${eventId}`, () => {
        this.loading.owner = "";
        this.getConfiguration();
      });
      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: { udid, owner: (owner || "").trim() },
          extra: {
            title: this.$t("action.update-device"),
            description: this.$t("common.processing"),
            eventId,
            isNotificationHidden: true,
          },
        })
      );
      if (res[0]) {
        this.loading.owner = "";
        this.getConfiguration();
      }
    },
    async uploadPairing() {
      this.error.uploadPairing = "";
      if (!this.upload.content) return;
      this.loading.uploadPairing = true;
      const taskAction = "upload-pairing";
      const eventId = this.getUuid();
      this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () => {
        this.error.uploadPairing = this.$t("error.generic_error");
        this.loading.uploadPairing = false;
      });
      this.core.$root.$once(`${taskAction}-completed-${eventId}`, () => {
        this.loading.uploadPairing = false;
        this.upload = {
          name: "",
          ip: "",
          encryption_password: "",
          content: "",
          filename: "",
        };
        if (this.$refs.pairingFile) this.$refs.pairingFile.value = "";
        this.getConfiguration();
      });
      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: {
            content: this.upload.content,
            filename: this.upload.filename,
            name: this.upload.name,
            ip: this.upload.ip,
            encryption_password: this.upload.encryption_password,
          },
          extra: {
            title: this.$t("action.upload-pairing"),
            description: this.$t("common.processing"),
            eventId,
          },
        })
      );
      if (res[0]) {
        this.error.uploadPairing = this.getErrorMessage(res[0]);
        this.loading.uploadPairing = false;
      }
    },
    async runBackup(udid) {
      this.error.runBackup = "";
      this.loading.backup = udid;
      const taskAction = "run-backup";
      const eventId = this.getUuid();
      this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () => {
        this.error.runBackup = this.$t("error.generic_error");
        this.loading.backup = "";
      });
      this.core.$root.$once(`${taskAction}-completed-${eventId}`, () => {
        this.loading.backup = "";
        this.getConfiguration();
      });
      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: { udid },
          extra: {
            title: this.$t("action.run-backup"),
            description: this.$t("common.processing"),
            eventId,
          },
        })
      );
      if (res[0]) {
        this.error.runBackup = this.getErrorMessage(res[0]);
        this.loading.backup = "";
      } else this.scheduleProgressPoll();
    },
    async deleteDevice(udid) {
      const taskAction = "delete-device";
      const eventId = this.getUuid();
      this.core.$root.$once(`${taskAction}-completed-${eventId}`, () => {
        this.getConfiguration();
      });
      await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: { udid, delete_backups: false },
          extra: {
            title: this.$t("action.delete-device"),
            description: this.$t("common.processing"),
            eventId,
          },
        })
      );
    },
    openRestore(d) {
      this.restore = {
        show: true,
        sourceUdid: d.udid,
        sourceName: d.name,
        snapshots: [],
        loadingSnapshots: true,
        snapshot: "",
        targetChoice: "same",
        targetUdid: "",
        loading: false,
        error: "",
      };
      this.loadSnapshots(d.udid);
    },
    closeRestore() {
      this.restore.show = false;
    },
    async loadSnapshots(udid) {
      const taskAction = "list-backups";
      const eventId = this.getUuid();
      this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () => {
        this.restore.loadingSnapshots = false;
        this.restore.error = this.$t("error.generic_error");
      });
      this.core.$root.$once(
        `${taskAction}-completed-${eventId}`,
        (ctx, res) => {
          this.restore.loadingSnapshots = false;
          this.restore.snapshots = (res.output && res.output.backups) || [];
        }
      );
      const r = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: { udid },
          extra: {
            title: this.$t("action.list-backups"),
            isNotificationHidden: true,
            eventId,
          },
        })
      );
      if (r[0]) {
        this.restore.loadingSnapshots = false;
        this.restore.error = this.getErrorMessage(r[0]);
      }
    },
    async doRestore() {
      if (!this.canRestore) return;
      this.restore.loading = true;
      this.restore.error = "";
      const target_udid =
        this.restore.targetChoice === "other"
          ? this.restore.targetUdid
          : this.restore.sourceUdid;
      const taskAction = "restore-backup";
      const eventId = this.getUuid();
      this.core.$root.$once(`${taskAction}-aborted-${eventId}`, () => {
        this.restore.loading = false;
        this.restore.error = this.$t("error.generic_error");
      });
      this.core.$root.$once(
        `${taskAction}-validation-failed-${eventId}`,
        () => {
          this.restore.loading = false;
          this.restore.error = this.$t("error.generic_error");
        }
      );
      this.core.$root.$once(`${taskAction}-completed-${eventId}`, () => {
        this.restore.loading = false;
        this.restore.show = false;
        this.getConfiguration();
      });
      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: {
            udid: this.restore.sourceUdid,
            snapshot: this.restore.snapshot,
            target_udid,
          },
          extra: {
            title: this.$t("action.restore-backup"),
            description: this.$t("common.processing"),
            eventId,
          },
        })
      );
      if (res[0]) {
        this.restore.loading = false;
        this.restore.error = this.getErrorMessage(res[0]);
      }
    },
  },
};
</script>

<style scoped lang="scss">
@import "../styles/carbon-utils";
.field {
  margin-top: $spacing-06;
}
.info-tile {
  margin-top: $spacing-06;
}
.section-first {
  margin-bottom: $spacing-03;
}
.section {
  margin-top: $spacing-06;
  margin-bottom: $spacing-03;
}
.steps {
  margin: $spacing-03 0 0 $spacing-05;
}
.steps li {
  margin-bottom: $spacing-03;
}
.devices {
  width: 100%;
  border-collapse: collapse;
  margin-top: $spacing-05;
}
.devices th,
.devices td {
  text-align: left;
  padding: $spacing-03 $spacing-04;
  border-bottom: 1px solid #e0e0e0;
  vertical-align: top;
}
.devices .udid {
  font-family: monospace;
  font-size: 0.75rem;
  color: #6f6f6f;
}
.devices .actions {
  white-space: nowrap;
}
.devices .actions .bx--btn {
  margin-right: $spacing-03;
}
.mode-select {
  padding: 2px 6px;
  min-height: 2rem;
}
.owner-input {
  padding: 2px 6px;
  min-height: 2rem;
  width: 12rem;
  max-width: 100%;
}
.restore-confirm {
  margin-top: $spacing-05;
  font-size: 0.875rem;
  color: #6f6f6f;
}
.ok {
  color: #24a148;
  font-weight: 600;
}
.bad {
  color: #da1e28;
  font-weight: 600;
}
.status {
  font-size: 0.75rem;
}
.last-error {
  color: #6f6f6f;
  max-width: 22rem;
  white-space: normal;
}
.run-bar {
  min-width: 9rem;
  margin: 0.35rem 0 0.2rem;
}
</style>
