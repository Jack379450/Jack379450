<template>
  <div class="users-page">
    <h2>Users</h2>

    <div class="users-container">
      <!-- Left Side: Group Tree -->
      <div class="group-tree-panel">
        <div class="panel-head">
          <h3>Groups</h3>
          <button class="btn" :disabled="loadingGroups" @click="refreshGroups">
            {{ loadingGroups ? "Loading..." : "Refresh" }}
          </button>
        </div>
        <div class="tree-container">
          <div class="tree-node" v-for="group in treeGroups" :key="group.id">
            <div 
              class="tree-node-header" 
              @click="toggleGroup(group)"
              :class="{ 'active': selectedGroupId === group.id }"
            >
              <span class="tree-node-icon">{{ group.children.length > 0 ? (group.expanded ? '▼' : '►') : '▸' }}</span>
              <span class="tree-node-label">{{ group.name }}</span>
            </div>
            <div v-if="group.expanded && group.children.length > 0" class="tree-node-children">
              <div 
                v-for="child in group.children" 
                :key="child.id"
                class="tree-node child"
              >
                <div 
                  class="tree-node-header" 
                  @click="selectGroup(child)"
                  :class="{ 'active': selectedGroupId === child.id }"
                >
                  <span class="tree-node-icon">▸</span>
                  <span class="tree-node-label">{{ child.name }}</span>
                </div>
              </div>
            </div>
          </div>
          <div v-if="!treeGroups.length" class="muted">No groups found.</div>
        </div>
      </div>

      <!-- Right Side: User Management -->
      <div class="user-management-panel">
        <section class="panel">
          <div class="panel-head">
            <h3>Add User</h3>
            <button class="btn" :disabled="submitting || loadingUsers" @click="submit">
              {{ submitting ? "Submitting..." : "Create / Overwrite" }}
            </button>
          </div>

          <div class="grid">
            <label>
              Username
              <input v-model.trim="form.username" type="text" placeholder="u10001" />
              <span v-if="fieldErrors.username" class="field-error">{{ fieldErrors.username }}</span>
            </label>
            <label>
              Password
              <input v-model="form.password" type="password" placeholder="Test@123456" />
              <span v-if="fieldErrors.password" class="field-error">{{ fieldErrors.password }}</span>
            </label>
            <label>
              Student ID
              <input v-model.trim="form.student_id" type="text" placeholder="2026001" />
              <span v-if="fieldErrors.student_id" class="field-error">{{ fieldErrors.student_id }}</span>
            </label>
            <label>
              Russian Name
              <input v-model.trim="form.russian_name" type="text" placeholder="Иван Иванов" />
              <span v-if="fieldErrors.russian_name" class="field-error">{{ fieldErrors.russian_name }}</span>
            </label>
            <label>
              Pinyin Name
              <input v-model.trim="form.pinyin_name" type="text" placeholder="Zhang San" />
              <span v-if="fieldErrors.pinyin_name" class="field-error">{{ fieldErrors.pinyin_name }}</span>
            </label>
            <label>
          Paid Flag (optional)
          <input v-model.trim="form.paid_flag" type="text" placeholder="$" maxlength="1" />
          <span v-if="fieldErrors.paid_flag" class="field-error">{{ fieldErrors.paid_flag }}</span>
        </label>
        <label>
          Users Group Code
          <select v-model="form.users_group_code">
            <option value="">Select Group Code</option>
            <option value="e">e</option>
            <option value="ii">ii</option>
            <option value="ks">ks</option>
            <option value="ms">ms</option>
            <option value="pe">pe</option>
          </select>
          <span v-if="fieldErrors.users_group_code" class="field-error">{{ fieldErrors.users_group_code }}</span>
        </label>
          </div>

          <div class="group-picker">
            <label>Groups (multi-select, CN)</label>

            <div class="combo" @click="focusGroupInput">
              <span v-for="cn in selectedGroups" :key="cn" class="chip">
                {{ cn }}
                <button class="chip-x" type="button" @click.stop="removeGroup(cn)">×</button>
              </span>

              <input
                ref="groupInputRef"
                v-model.trim="groupKeyword"
                class="group-input"
                type="text"
                placeholder="Type to search or input a group CN, then Enter"
                @focus="dropdownOpen = true"
                @keydown.enter.prevent="addTypedGroup"
                @keydown.esc="dropdownOpen = false"
              />
            </div>

            <div v-if="dropdownOpen" class="dropdown">
              <button
                v-for="g in filteredGroups"
                :key="g.cn"
                type="button"
                class="dropdown-item"
                @click="pickGroup(g.cn)"
              >
                {{ g.cn }}
              </button>
              <button
                v-if="groupKeyword && !hasExactGroup"
                type="button"
                class="dropdown-item create"
                @click="addTypedGroup"
              >
                Use "{{ groupKeyword }}"
              </button>
              <div v-if="!filteredGroups.length && !(groupKeyword && !hasExactGroup)" class="muted">
                No groups matched.
              </div>
            </div>
            <span v-if="fieldErrors.groups" class="field-error">{{ fieldErrors.groups }}</span>
          </div>

          <p v-if="submitMessage" class="ok">{{ submitMessage }}</p>
          <p v-if="error" class="error">{{ error }}</p>
        </section>

        <section class="panel">
          <div class="panel-head">
            <h3>User List {{ selectedGroupName ? `(Group: ${selectedGroupName})` : '' }}</h3>
            <div class="panel-actions">
              <input
                v-model.trim="userKeyword"
                type="text"
                class="search-input"
                placeholder="Search username / display name / UPN / DN"
              />
              <button class="btn" :disabled="loadingUsers" @click="refreshUsers">
                {{ loadingUsers ? "Loading..." : "Refresh" }}
              </button>
            </div>
          </div>

          <div class="table-wrap">
            <table class="user-table">
              <thead>
                <tr>
                  <th>Username</th>
                  <th>Display Name</th>
                  <th>UPN</th>
                  <th>DN</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="u in paginatedUsers" :key="u.dn">
                  <td class="mono">{{ u.sAMAccountName || "-" }}</td>
                  <td>{{ u.displayName || "-" }}</td>
                  <td class="mono">{{ u.userPrincipalName || "-" }}</td>
                  <td class="dn">{{ u.dn }}</td>
                </tr>
                <tr v-if="!filteredUsers.length" class="empty-row">
                  <td colspan="4" class="muted">No users found.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="pager" v-if="filteredUsers.length">
            <div class="pager-block pager-summary">
              <span class="muted">Total</span>
              <strong>{{ filteredUsers.length }}</strong>
              <span class="muted">users</span>
            </div>
            <div class="pager-block pager-size">
              <label>
                Page size
                <select v-model.number="pageSize">
                  <option :value="10">10</option>
                  <option :value="20">20</option>
                  <option :value="50">50</option>
                </select>
              </label>
            </div>

            <div class="pager-block pager-nav">
              <button class="btn pager-btn" :disabled="currentPage <= 1" @click="goPrevPage">Prev</button>
              <span class="page-indicator">Page {{ currentPage }} / {{ totalPages }}</span>
              <button class="btn pager-btn" :disabled="currentPage >= totalPages" @click="goNextPage">Next</button>
            </div>
          </div>

          <p class="muted">Delete feature will be added next.</p>
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { apiAddUser, apiListLdapGroups, apiListLdapUsers } from "../api/client";

const users = ref([]);
const groups = ref([]);
const loadingUsers = ref(false);
const loadingGroups = ref(false);
const submitting = ref(false);
const error = ref("");
const fieldErrors = ref({});
const submitMessage = ref("");
const groupKeyword = ref("");
const selectedGroups = ref([]);
const dropdownOpen = ref(false);
const groupInputRef = ref(null);
const userKeyword = ref("");
const currentPage = ref(1);
const pageSize = ref(10);
const selectedGroupId = ref(null);
const selectedGroupName = ref(null);

const form = ref({
  username: "",
  password: "",
  student_id: "",
  russian_name: "",
  pinyin_name: "",
  paid_flag: "",
  users_group_code: "",
});

// 模拟树形结构数据
const treeGroups = computed(() => {
  // 这里根据实际的groups数据构建树形结构
  // 目前使用模拟数据来展示树形结构
  return [
    {
      id: "students",
      name: "Students",
      expanded: true,
      children: [
        {
          id: "e",
          name: "e",
          children: [
            { id: "e_2024", name: "2024" },
            { id: "e_2025", name: "2025" },
            { id: "e_62", name: "62" },
            { id: "e_63_24", name: "63/24" },
            { id: "e_64_25", name: "64/25" }
          ]
        },
        {
          id: "ii",
          name: "ii",
          children: [
            { id: "ii_2025", name: "2025" }
          ]
        },
        {
          id: "ks",
          name: "ks",
          children: [
            { id: "ks_25_24", name: "25/24" },
            { id: "ks_26_25", name: "26/25" }
          ]
        },
        {
          id: "ms",
          name: "ms",
          children: [
            { id: "ms_10_24", name: "10/24" },
            { id: "ms_11_25", name: "11/25" },
            { id: "ms_9", name: "9" }
          ]
        },
        {
          id: "pe",
          name: "pe",
          children: [
            { id: "pe_24", name: "24" }
          ]
        }
      ]
    }
  ];
});

const filteredGroups = computed(() => {
  const kw = groupKeyword.value.toLowerCase();
  const available = groups.value.filter((g) => !selectedGroups.value.includes(g.cn));
  if (!kw) return available.slice(0, 20);
  return available.filter((g) => (g.cn || "").toLowerCase().includes(kw)).slice(0, 20);
});

const hasExactGroup = computed(() => {
  const kw = groupKeyword.value.trim().toLowerCase();
  if (!kw) return false;
  return groups.value.some((g) => (g.cn || "").toLowerCase() === kw);
});

const filteredUsers = computed(() => {
  let result = users.value;
  
  // 根据选中的组过滤用户
  if (selectedGroupId.value) {
    // 提取组代码（如从 'e_2024' 中提取 'e'）
    const groupCode = selectedGroupId.value.split('_')[0];
    result = result.filter((u) => u.users_group_code === groupCode);
  }
  
  // 根据搜索关键词过滤
  const kw = userKeyword.value.trim().toLowerCase();
  if (kw) {
    result = result.filter((u) => {
      const fields = [u.sAMAccountName, u.displayName, u.userPrincipalName, u.dn, u.users_group_code];
      return fields.some((value) => (value || "").toLowerCase().includes(kw));
    });
  }
  
  return result;
});

const totalPages = computed(() => Math.max(1, Math.ceil(filteredUsers.value.length / pageSize.value)));

const paginatedUsers = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  return filteredUsers.value.slice(start, start + pageSize.value);
});

function pickGroup(cn) {
  if (!cn || selectedGroups.value.includes(cn)) return;
  selectedGroups.value.push(cn);
  groupKeyword.value = "";
  dropdownOpen.value = false;
}

function addTypedGroup() {
  const typed = groupKeyword.value.trim();
  if (!typed) return;
  pickGroup(typed);
}

function removeGroup(cn) {
  selectedGroups.value = selectedGroups.value.filter((x) => x !== cn);
}

function focusGroupInput() {
  groupInputRef.value?.focus();
}

function onClickOutside(event) {
  if (!event.target.closest(".group-picker")) {
    dropdownOpen.value = false;
  }
}

function toggleGroup(group) {
  if (group.children.length > 0) {
    group.expanded = !group.expanded;
  } else {
    selectGroup(group);
  }
}

function selectGroup(group) {
  selectedGroupId.value = group.id;
  selectedGroupName.value = group.name;
  currentPage.value = 1;
}

async function refreshUsers() {
  loadingUsers.value = true;
  error.value = "";
  try {
    users.value = await apiListLdapUsers();
  } catch (e) {
    error.value = e?.message || String(e);
  } finally {
    loadingUsers.value = false;
  }
}

function goPrevPage() {
  if (currentPage.value > 1) {
    currentPage.value -= 1;
  }
}

function goNextPage() {
  if (currentPage.value < totalPages.value) {
    currentPage.value += 1;
  }
}

async function refreshGroups() {
  loadingGroups.value = true;
  error.value = "";
  try {
    groups.value = await apiListLdapGroups();
  } catch (e) {
    error.value = e?.message || String(e);
  } finally {
    loadingGroups.value = false;
  }
}

async function submit() {
  submitting.value = true;
  error.value = "";
  fieldErrors.value = {};
  submitMessage.value = "";

  try {
    const payload = {
      ...form.value,
      paid_flag: form.value.paid_flag || null,
      users_group_code: form.value.users_group_code || null,
      groups: selectedGroups.value,
    };

    const res = await apiAddUser(payload);
    submitMessage.value = `Success: ${res.username} (${res.created ? "created" : "updated"}).`;
    await refreshUsers();
  } catch (e) {
    const detail = e?.detail;
    if (Array.isArray(detail)) {
      const nextFieldErrors = {};
      for (const item of detail) {
        const path = Array.isArray(item?.loc) ? item.loc : [];
        const field = path[0] === "body" ? path[path.length - 1] : null;
        if (!field || nextFieldErrors[field]) continue;
        nextFieldErrors[field] = item?.msg || "Invalid value";
      }

      if (Object.keys(nextFieldErrors).length) {
        fieldErrors.value = nextFieldErrors;
      } else {
        error.value = e?.message || String(e);
      }
    } else {
      error.value = e?.message || String(e);
    }
  } finally {
    submitting.value = false;
  }
}

onMounted(async () => {
  document.addEventListener("click", onClickOutside);
  await Promise.all([refreshUsers(), refreshGroups()]);
});

onUnmounted(() => {
  document.removeEventListener("click", onClickOutside);
});

watch([userKeyword, pageSize, selectedGroupId], () => {
  currentPage.value = 1;
});

watch(totalPages, (next) => {
  if (currentPage.value > next) {
    currentPage.value = next;
  }
});
</script>

<style scoped>
.users-page { display: grid; gap: 16px; }
.users-container {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 16px;
  min-height: 600px;
}

/* Group Tree Panel */
.group-tree-panel {
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  background: #fff;
  display: flex;
  flex-direction: column;
}
.group-tree-panel .panel-head {
  padding: 14px;
  border-bottom: 1px solid #e8e8e8;
  margin-bottom: 0;
}
.tree-container {
  padding: 10px;
  overflow-y: auto;
  flex: 1;
  max-height: 700px;
}
.tree-node {
  margin-bottom: 4px;
}
.tree-node-header {
  display: flex;
  align-items: center;
  padding: 6px 8px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.tree-node-header:hover {
  background: #f3f4f6;
}
.tree-node-header.active {
  background: #eef4ff;
  color: #2563eb;
  font-weight: 500;
}
.tree-node-icon {
  margin-right: 8px;
  font-size: 12px;
  width: 12px;
  text-align: center;
}
.tree-node-label {
  flex: 1;
  font-size: 14px;
}
.tree-node-children {
  margin-left: 20px;
  margin-top: 4px;
}
.tree-node.child {
  margin-bottom: 2px;
}

/* User Management Panel */
.user-management-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.panel {
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  padding: 14px;
  background: #fff;
}
.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.panel-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.search-input {
  width: 320px;
  max-width: 52vw;
}
.grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(220px, 1fr));
  gap: 10px;
}
label { display: grid; gap: 6px; font-size: 14px; }
input {
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 8px 10px;
}
.btn {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  background: #f7f7f7;
  cursor: pointer;
  transition: all 0.2s ease;
}
.btn:hover {
  background: #e5e7eb;
}
.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.group-picker { margin-top: 12px; display: grid; gap: 8px; position: relative; }
.combo {
  min-height: 42px;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 4px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.group-input {
  border: none;
  outline: none;
  min-width: 280px;
  flex: 1;
}
.dropdown {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: #fff;
  max-height: 220px;
  overflow: auto;
  padding: 6px;
  display: grid;
  gap: 4px;
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  z-index: 10;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
}
.dropdown-item {
  text-align: left;
  border: 1px solid transparent;
  border-radius: 6px;
  background: #fff;
  padding: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.dropdown-item:hover { background: #f3f4f6; }
.dropdown-item.create { color: #1d4ed8; }
.chip {
  background: #eef4ff;
  color: #224;
  border: 1px solid #cfe0ff;
  border-radius: 999px;
  padding: 2px 8px;
  font-size: 12px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.chip-x {
  border: none;
  background: transparent;
  color: #334155;
  padding: 0;
  width: 16px;
  height: 16px;
  line-height: 16px;
  cursor: pointer;
}
.table-wrap {
  overflow: auto;
  border: 1px solid #eceff3;
  border-radius: 12px;
  background: linear-gradient(180deg, #fbfdff 0%, #ffffff 100%);
}
.user-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
}
.user-table th,
.user-table td {
  border-bottom: 1px solid #edf0f3;
  padding: 11px 14px;
  text-align: left;
  vertical-align: top;
}
.user-table th {
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #64748b;
  background: #f8fafc;
  position: sticky;
  top: 0;
  z-index: 1;
}
.user-table tbody tr:hover {
  background: #f8fbff;
}
.user-table tbody tr:last-child td {
  border-bottom: none;
}
.mono {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
}
.dn {
  max-width: 420px;
  word-break: break-all;
  color: #334155;
}
.empty-row td {
  text-align: center;
  padding: 20px 12px;
}
.pager {
  margin-top: 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.pager-block {
  display: flex;
  align-items: center;
  gap: 10px;
}
.pager-summary {
  min-width: 150px;
}
.pager-summary strong {
  font-size: 20px;
  line-height: 1;
  color: #0f172a;
}
.pager-size label {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #334155;
}
.pager-nav {
  margin-left: auto;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 4px;
  gap: 6px;
  background: #f8fafc;
}
.pager-btn {
  min-width: 72px;
  background: #fff;
}
.page-indicator {
  font-size: 14px;
  color: #475569;
  padding: 0 6px;
}
select {
  border: 1px solid #d2d8e0;
  border-radius: 8px;
  padding: 6px 8px;
  margin-left: 0;
  background: #fff;
  cursor: pointer;
}
.error {
  color: #b00020;
  background: #fde7ea;
  border: 1px solid #f5c2c7;
  padding: 8px;
  border-radius: 8px;
  white-space: pre-wrap;
}
.field-error {
  color: #b00020;
  font-size: 12px;
  line-height: 1.3;
}
.ok {
  color: #14532d;
  background: #dcfce7;
  border: 1px solid #86efac;
  padding: 8px;
  border-radius: 8px;
}
.muted { color: #777; }

/* Responsive Design */
@media (max-width: 1024px) {
  .users-container {
    grid-template-columns: 250px 1fr;
  }
}

@media (max-width: 800px) {
  .users-container {
    grid-template-columns: 1fr;
  }
  .group-tree-panel {
    order: 2;
  }
  .user-management-panel {
    order: 1;
  }
  .grid { grid-template-columns: 1fr; }
  .group-input { min-width: 180px; }
  .panel-head {
    flex-direction: column;
    align-items: stretch;
  }
  .panel-actions {
    width: 100%;
  }
  .search-input {
    width: 100%;
    max-width: none;
  }
  .user-table th,
  .user-table td {
    padding: 10px;
  }
  .pager {
    align-items: stretch;
  }
  .pager-summary {
    min-width: 0;
  }
  .pager-size {
    width: 100%;
  }
  .pager-size label {
    width: 100%;
    justify-content: space-between;
  }
  .pager-nav {
    width: 100%;
    justify-content: space-between;
    margin-left: 0;
  }
  .page-indicator {
    margin: 0 auto;
  }
}
</style>
