# Ideal Direct SOP Automation Workflow

**Client:** Sim Mahon - Amazon Seller (Ideal Direct)
**Project:** Convert business SOPs to Claude Desktop skills
**Date:** 2025-10-22
**Agent:** Agent-33 Skills Maker

---

## Executive Summary

Converting 4 Ideal Direct SOPs into Claude Desktop skills with browser-based automation using Playwright MCP. Token management handled by MCP efficiency skill (already built).

**SOP Files:**
1. SOP-F.4.B - Add joiners/leavers to A4G Payroll template (Finance)
2. SOP-F.4.E - Summarise All Working Hours (Finance)
3. SOP-F.18.A - PDM Audit (Finance, 615KB)
4. SC.15.A - Add Purchase Order to CU (Supply Chain, 1MB)

---

## Complete Automation Workflow

```mermaid
%%{init: {'theme':'dark', 'themeVariables': {
  'primaryColor': 'transparent',
  'primaryTextColor': '#ffffff',
  'primaryBorderColor': '#ffffff',
  'lineColor': '#ffffff',
  'secondaryColor': 'transparent',
  'tertiaryColor': 'transparent',
  'background': '#000000',
  'mainBkg': 'transparent',
  'secondBkg': 'transparent',
  'tertiaryBkg': 'transparent',
  'fontSize': '14px'
}}}%%

flowchart LR
    A["📋 User<br/>Activate SOP<br/>Claude Desktop"] --> B["🎯 MCP Efficiency<br/>Enable Token<br/>Management"]
    B --> C["🎭 Playwright<br/>Open WorkSmarter<br/>Limited Query"]
    C --> D["📁 Filesystem<br/>Save Report<br/>Not Display"]
    D --> E["🎭 Playwright<br/>Navigate Excel<br/>Minimal DOM"]
    E --> F["🎭 Playwright<br/>Update Cells<br/>Target Only"]
    F --> G["📸 Playwright<br/>Screenshot Audit<br/>Save to File"]
    G --> H["🎭 Playwright<br/>Open ClickUp<br/>Create Task"]
    H --> I["✅ Complete<br/>Token Budget<br/>Under Limit"]

    classDef default fill:transparent,stroke:#ffffff,stroke-width:2px,color:#ffffff,padding:15px

    class A,B,C,D,E,F,G,H,I default
```

---

## Required MCPs and Skills

### MCP Requirements (Browser-Based)

<table width="100%">
<tr>
<td width="50%" valign="top">

**Required MCPs (All Installed ✅)**

**1. Playwright MCP**
- ✅ Already installed
- **Primary automation tool**
- Handles:
  - WorkSmarter login/navigation
  - Excel Online (SharePoint)
  - ClickUp task creation
  - Form filling
  - Data extraction
  - Screenshot validation

**2. Filesystem MCP**
- ✅ Already installed
- Purpose:
  - Save downloaded reports
  - Read CSV/Excel from downloads
  - Store screenshots for audit

</td>
<td width="50%" valign="top">

**No Additional MCPs Needed!**

**Everything runs in browser:**
- WorkSmarter → Playwright navigates
- Excel Online → Playwright fills cells
- ClickUp → Playwright creates tasks
- SharePoint → Playwright opens links

**Benefits:**
- No Excel MCP needed
- No Microsoft Graph API
- No authentication complexity
- Uses existing login sessions
- Works on Windows PC

**Token Management:**
- MCP efficiency skill prevents overflow
- Screenshot audit without token cost
- Minimal DOM queries only

</td>
</tr>
</table>

### Skill Requirements

**1. MCP Response Optimization** ✅
- Already exists: `/output/mcp-response-optimization/`
- **MUST deploy first** before SOP skills
- Prevents token overflow from Playwright
- Saves screenshots instead of displaying
- Limits DOM queries to specific elements

**2. Ideal Direct SOP Assistant** (To Build)
- Convert from 4 SOPs
- Activates on keywords: "payroll", "joiners", "leavers", "working hours", "A4G", "purchase order", "PDM audit"

---

## SOP F.4.B: Payroll Joiners/Leavers Workflow

```mermaid
%%{init: {'theme':'dark', 'themeVariables': {
  'primaryColor': 'transparent',
  'primaryTextColor': '#ffffff',
  'primaryBorderColor': '#ffffff',
  'lineColor': '#ffffff',
  'secondaryColor': 'transparent',
  'tertiaryColor': 'transparent',
  'background': '#000000',
  'mainBkg': 'transparent',
  'secondBkg': 'transparent',
  'tertiaryBkg': 'transparent',
  'fontSize': '14px'
}}}%%

flowchart LR
    A["📥 Step 1<br/>Download Report<br/>WorkSmarter"] --> B["👤 Extract Data<br/>Juan (Starter)<br/>Roy (Leaver)"]
    B --> C["📂 Step 2<br/>Open Template<br/>SharePoint Excel"]
    C --> D["✏️ Update Roy<br/>Status: Leaver<br/>Date: 27/05/25"]
    D --> E["➕ Step 3<br/>Add Juan<br/>New Row"]
    E --> F["💷 Input Details<br/>£12.50/hr<br/>Status: Starter"]
    F --> G["🧮 Verify Formulas<br/>Check Totals<br/>Include New Row"]
    G --> H["✅ Complete<br/>Save Template<br/>Ready for A4G"]

    classDef default fill:transparent,stroke:#ffffff,stroke-width:2px,color:#ffffff,padding:15px

    class A,B,C,D,E,F,G,H default
```

### Step-by-Step Automation

**Step 1: WorkSmarter (Playwright)**
```javascript
browser_navigate("https://worksmarter.com")
browser_click("Reports")
browser_click("Joiners and Leavers")
browser_click("Download")
// Report saves to Downloads folder
// MCP Efficiency: Don't display file contents
```

**Step 2: SharePoint Excel (Playwright)**
```javascript
browser_navigate("sharepoint_payroll_template_link")
browser_click("Payroll Template.xlsx")
// Excel opens in browser
browser_click("Cell A45") // Roy Keane row
browser_type("Leaver", ref="status_dropdown")
browser_type("27/05/2025", ref="leave_date")
```

**Step 3: Add New Starter (Playwright)**
```javascript
browser_click("Insert Row After A50")
browser_type("Juan Sebastien Veron", ref="employee_name")
browser_type("£12.50", ref="hourly_rate")
browser_type("Starter", ref="status_dropdown")
browser_type("27/05/2025", ref="start_date")

// Verify formulas include new row
browser_evaluate("SUM(B2:B51)") // Check total includes Juan
browser_click("Save")
```

**Token Budget:**
- Step 1: 400 tokens (navigate + download)
- Step 2: 600 tokens (Excel navigation + update)
- Step 3: 500 tokens (add row + validate)
- **Total: 1,500 tokens** ✅

---

## SOP F.4.E: Working Hours Summary Workflow

```mermaid
%%{init: {'theme':'dark', 'themeVariables': {
  'primaryColor': 'transparent',
  'primaryTextColor': '#ffffff',
  'primaryBorderColor': '#ffffff',
  'lineColor': '#ffffff',
  'secondaryColor': 'transparent',
  'tertiaryColor': 'transparent',
  'background': '#000000',
  'mainBkg': 'transparent',
  'secondBkg': 'transparent',
  'tertiaryBkg': 'transparent',
  'fontSize': '14px'
}}}%%

flowchart LR
    A["📥 Step 1<br/>Download Reports<br/>Hours/Holidays"] --> B["📊 Collate Data<br/>Single Sheet<br/>3 Reports"]
    B --> C["📑 Step 2<br/>Create Tabs<br/>Hours + Holidays"]
    C --> D["🧮 Calculate Total<br/>Hours + Holidays<br/>Combined Column"]
    D --> E["📂 Step 3<br/>Open A4G<br/>Template"]
    E --> F["✏️ Overwrite Data<br/>Input Hours<br/>Verify Totals"]
    F --> G["✅ Validation<br/>Match Totals<br/>Summary Sheet"]
    G --> H["📤 Send Review<br/>To Line<br/>Manager"]

    classDef default fill:transparent,stroke:#ffffff,stroke-width:2px,color:#ffffff,padding:15px

    class A,B,C,D,E,F,G,H default
```

### Step-by-Step Automation

**Step 1: Download Reports (Playwright)**
```javascript
// Download approved hours
browser_navigate("worksmarter.com/reports/hours")
browser_click("Approved Hours")
browser_click("Download")

// Download holidays
browser_navigate("worksmarter.com/reports/holidays")
browser_click("Download")

// Download absences (if any)
browser_navigate("worksmarter.com/reports/absences")
browser_click("Download")
```

**Step 2: Process in Excel Online (Playwright)**
```javascript
browser_navigate("sharepoint_working_hours_template")
browser_click("New Tab")
browser_type("Hours", ref="tab_name")
browser_click("New Tab")
browser_type("Holidays", ref="tab_name")

// Paste data from downloads (manual or automated)
browser_click("Cell A1")
browser_type("=Hours!A:A + Holidays!A:A", ref="total_formula")
```

**Step 3: Update A4G Template (Playwright)**
```javascript
browser_navigate("sharepoint_a4g_template")
browser_click("Hours worked in pay period column")
browser_type("hours_data", ref="column_B")

// Verify totals
browser_evaluate("SUM(B2:B50)")
const template_total = browser_locator(".total-hours").textContent()
const summary_total = browser_locator(".summary-total").textContent()

if (template_total === summary_total) {
  browser_click("Save")
  // Success
} else {
  // Flag error
}
```

**Token Budget:**
- Step 1: 600 tokens (3 downloads)
- Step 2: 700 tokens (Excel tab creation + formulas)
- Step 3: 500 tokens (update template + validation)
- **Total: 1,800 tokens** ✅

---

## ClickUp Integration Workflow

```mermaid
%%{init: {'theme':'dark', 'themeVariables': {
  'primaryColor': 'transparent',
  'primaryTextColor': '#ffffff',
  'primaryBorderColor': '#ffffff',
  'lineColor': '#ffffff',
  'secondaryColor': 'transparent',
  'tertiaryColor': 'transparent',
  'background': '#000000',
  'mainBkg': 'transparent',
  'secondBkg': 'transparent',
  'tertiaryBkg': 'transparent',
  'fontSize': '14px'
}}}%%

flowchart LR
    A["✅ SOP<br/>Complete<br/>In Claude"] --> B["🎭 Playwright<br/>Open ClickUp<br/>Navigate Tasks"]
    B --> C["🎭 Playwright<br/>Create Task<br/>Manager Review"]
    C --> D["🎭 Playwright<br/>Attach Files<br/>Template Link"]
    D --> E["🎭 Playwright<br/>Set Due Date<br/>Assign Manager"]
    E --> F["📧 ClickUp<br/>Auto-Notify<br/>Manager"]

    classDef default fill:transparent,stroke:#ffffff,stroke-width:2px,color:#ffffff,padding:15px

    class A,B,C,D,E,F default
```

### ClickUp Task Creation

```javascript
// After SOP completion
browser_navigate("clickup.com/tasks")
browser_click("New Task")
browser_type("Payroll Joiners/Leavers - Fortnight 8", ref="task_name")
browser_type("Ready for manager review", ref="task_description")
browser_click("Attach Link")
browser_type("sharepoint_template_link", ref="attachment_url")
browser_click("Assign to: Line Manager")
browser_click("Due Date: Tomorrow")
browser_click("Create Task")

// ClickUp auto-sends notification email
```

**Token Budget:** 300 tokens ✅

---

## MCP Efficiency Constraints

### Playwright Token Management

**Rule 1: Minimal DOM Queries**
```javascript
// ❌ NEVER:
browser_snapshot() // Full page HTML = 50,000+ tokens

// ✅ ALWAYS:
browser_locator('.employee-name').textContent() // 10 tokens
```

**Rule 2: Screenshots - Save, Never Display**
```javascript
// ❌ NEVER:
const screenshot = browser_take_screenshot() // 125,000+ tokens

// ✅ ALWAYS:
browser_take_screenshot({ path: '/outputs/payroll_audit.png' })
// Returns: "Screenshot saved: /outputs/payroll_audit.png" (20 tokens)
```

**Rule 3: Target Specific Elements**
```javascript
// ✅ Good - specific cell
browser_click(ref="A45") // Roy Keane row

// ✅ Good - specific field
browser_type("Leaver", ref="status_dropdown")

// ❌ Bad - full table
browser_locator('table').innerHTML() // 10,000+ tokens
```

**Rule 4: Save Large Responses**
```javascript
// If WorkSmarter returns large report
const report_data = browser_locator('.report-table').textContent()

// Save to file, don't display
filesystem.write_file({
  path: '/outputs/joiners_leavers_report.txt',
  content: report_data
})

return "Report saved: /outputs/joiners_leavers_report.txt"
// NOT: return report_data (would be 50,000+ tokens)
```

---

## Deployment Workflow

```mermaid
%%{init: {'theme':'dark', 'themeVariables': {
  'primaryColor': 'transparent',
  'primaryTextColor': '#ffffff',
  'primaryBorderColor': '#ffffff',
  'lineColor': '#ffffff',
  'secondaryColor': 'transparent',
  'tertiaryColor': 'transparent',
  'background': '#000000',
  'mainBkg': 'transparent',
  'secondBkg': 'transparent',
  'tertiaryBkg': 'transparent',
  'fontSize': '14px'
}}}%%

flowchart LR
    A["📦 Package 1<br/>MCP Efficiency<br/>(Already Built)"] --> B["👤 Finance Team<br/>Import to<br/>Claude Desktop"]
    B --> C["📦 Package 2<br/>Ideal Direct SOPs<br/>(To Build)"]
    C --> D["👤 Finance Team<br/>Import to<br/>Claude Desktop"]
    D --> E["✅ Both Active<br/>Ready for<br/>Automation"]
    E --> F["🎯 Test SOP F.4.B<br/>End-to-End<br/>Validation"]

    classDef default fill:transparent,stroke:#ffffff,stroke-width:2px,color:#ffffff,padding:15px

    class A,B,C,D,E,F default
```

### Deployment Steps

**Phase 1: MCP Efficiency Skill**
1. Locate: `/output/mcp-response-optimization/mcp-response-optimization.zip`
2. Claude Desktop → Settings → Skills → Add Skill
3. Upload zip file
4. Verify "Active" status

**Phase 2: Ideal Direct SOP Skill** (After Generation)
1. Generate using Agent-33: `./run_agent_33.py sop --input "SOP-F.4.B..."`
2. Locate: `/output/ideal-direct-sop-assistant/ideal-direct-sop-assistant.zip`
3. Claude Desktop → Settings → Skills → Add Skill
4. Upload zip file
5. Test activation with: "Help me process payroll joiners and leavers"

**Phase 3: Validation**
1. Finance team runs SOP F.4.B end-to-end
2. Verify token usage stays under 2,000 tokens per step
3. Check screenshots save correctly
4. Validate ClickUp task creation
5. Confirm Excel formulas updated correctly

---

## Token Budget Summary

| SOP | Steps | Estimated Tokens | Status |
|-----|-------|------------------|--------|
| F.4.B Payroll Joiners/Leavers | 3 | 1,500 | ✅ Safe |
| F.4.E Working Hours Summary | 3 | 1,800 | ✅ Safe |
| SC.15.A Purchase Order | TBD | TBD | Pending |
| F.18.A PDM Audit | TBD | TBD | Pending |

**Total Budget per SOP:** <2,000 tokens per complete workflow ✅

---

## Systems Integration Map

<table width="100%">
<tr>
<td width="33%" valign="top">

**WorkSmarter (HR System)**
- Login: Browser automation
- Reports: Playwright navigation
- Downloads: Filesystem save
- Token cost: ~400 tokens per report

</td>
<td width="33%" valign="top">

**SharePoint/Excel Online**
- Access: Browser automation
- Templates: Navigate via links
- Cell updates: Playwright form fill
- Token cost: ~600 tokens per update

</td>
<td width="33%" valign="top">

**ClickUp (Task Management)**
- Access: Browser automation
- Task creation: Playwright form fill
- Notifications: Automatic
- Token cost: ~300 tokens per task

</td>
</tr>
</table>

---

## Success Criteria

This automation is successful when:
- ✅ No SOP workflow exceeds 2,000 tokens total
- ✅ Playwright queries use minimal DOM selectors
- ✅ Screenshots save to files, never display in chat
- ✅ Excel formulas validate correctly before saving
- ✅ ClickUp tasks auto-create with correct assignments
- ✅ Finance team can run SOPs without technical knowledge
- ✅ Audit trail maintained via screenshots and file saves

---

## Next Steps

1. **Package MCP Efficiency Skill** - Zip existing skill for deployment
2. **Test SOP Parser** - Run Agent-33 parser on SOP-F.4.B
3. **Generate First SOP Skill** - Create ideal-direct-payroll-joiners-leavers
4. **Review Remaining SOPs** - Map SC.15.A and F.18.A workflows
5. **Deploy to Finance Team** - Import skills to Claude Desktop
6. **End-to-End Testing** - Validate full automation workflow

---

**Document Version:** 1.0
**Created:** 2025-10-22
**Location:** `/Sub-Agents/Agent-33-Skills-Maker/SIM-SOP-CONV-SKILLS/`
**Agent:** Agent-33 Skills Maker
