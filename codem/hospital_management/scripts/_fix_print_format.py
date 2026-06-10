import frappe

NEW_HTML = r'''<style>
  .doc-print { font-family: "Helvetica Neue", "Arial", sans-serif; color: #111; font-size: 12px; line-height: 1.5; }
  .doc-print h1, .doc-print h2, .doc-print h3, .doc-print h4 { margin: 0; font-weight: 700; color: #0b3556; }
  .doc-print table { border-collapse: collapse; width: 100%; }
  .doc-print .muted { color: #6b7280; }
  .doc-print .row { display: table; width: 100%; }
  .doc-print .col { display: table-cell; vertical-align: top; }

  .lh { border-bottom: 3px solid #0b3556; padding-bottom: 12px; margin-bottom: 14px; }
  .lh .name { font-family: "Times New Roman", Georgia, serif; font-size: 26px; letter-spacing: 1px; color: #0b3556; }
  .lh .tag { font-size: 10.5px; color: #6b7280; letter-spacing: 1.5px; text-transform: uppercase; margin-top: 2px; }
  .lh .info { font-size: 10.5px; color: #374151; text-align: right; line-height: 1.7; }
  .lh .logo { width: 56px; height: 56px; border: 2px solid #0b3556; border-radius: 6px; text-align: center; line-height: 52px; font-size: 30px; font-weight: 800; color: #0b3556; font-family: "Times New Roman", serif; }

  .doc-title { text-align: center; margin: 16px 0 10px; padding: 6px 0; border-top: 1px solid #0b3556; border-bottom: 1px solid #0b3556; font-size: 14px; font-weight: 700; letter-spacing: 4px; color: #0b3556; text-transform: uppercase; }

  .meta { font-size: 11px; margin: 8px 0 14px; color: #374151; }
  .meta .lbl { color: #6b7280; }

  .sect { margin: 12px 0; }
  .sect-title { font-size: 10.5px; font-weight: 700; letter-spacing: 2.5px; color: #0b3556; text-transform: uppercase; border-bottom: 1px solid #cbd5e1; padding-bottom: 4px; margin-bottom: 8px; }
  .kv { font-size: 11.5px; padding: 3px 0; }
  .kv b { color: #111; display: inline-block; min-width: 110px; }

  .tbl { font-size: 11.5px; margin-top: 4px; }
  .tbl th { text-align: left; padding: 7px 8px; background: #f4f6f9; border-bottom: 2px solid #0b3556; font-size: 10.5px; letter-spacing: 1px; text-transform: uppercase; color: #0b3556; }
  .tbl td { padding: 7px 8px; border-bottom: 1px solid #e5e7eb; }
  .tbl tr:last-child td { border-bottom: none; }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  .ctr { text-align: center; }

  .totals { margin-top: 6px; width: 50%; margin-left: auto; }
  .totals td { padding: 4px 8px; font-size: 11.5px; }
  .totals .lbl { color: #6b7280; text-align: right; }
  .totals .val { text-align: right; font-variant-numeric: tabular-nums; }
  .totals .gt td { border-top: 2px solid #0b3556; border-bottom: 2px solid #0b3556; font-weight: 700; font-size: 13px; color: #0b3556; padding: 8px; }

  .pay-box { border: 1px solid #cbd5e1; padding: 10px 14px; margin-top: 14px; }
  .pay-box td { font-size: 11.5px; padding: 4px 12px; }
  .pay-box .lbl { color: #6b7280; text-transform: uppercase; font-size: 10px; letter-spacing: 1.2px; }
  .pay-box .v { font-weight: 700; font-variant-numeric: tabular-nums; }
  .pay-box .paid { color: #047857; }
  .pay-box .pending { color: #b45309; }

  .stamp { display: inline-block; padding: 4px 14px; border: 2px solid; font-size: 11px; font-weight: 700; letter-spacing: 2.5px; text-transform: uppercase; }
  .stamp-paid { color: #047857; border-color: #047857; }
  .stamp-pending { color: #b45309; border-color: #b45309; }
  .stamp-unpaid { color: #b91c1c; border-color: #b91c1c; }

  .sig-row { margin-top: 38px; }
  .sig-block { float: right; text-align: center; width: 240px; }
  .sig-line { border-top: 1px solid #111; padding-top: 4px; font-size: 11px; }
  .sig-meta { font-size: 10px; color: #6b7280; margin-top: 1px; }

  .advice { margin-top: 16px; padding-top: 10px; border-top: 1px dashed #cbd5e1; font-size: 10.5px; color: #374151; line-height: 1.7; }
  .advice b { color: #0b3556; }

  .empty-note { padding: 14px; text-align: center; font-size: 11px; color: #6b7280; font-style: italic; border: 1px dashed #cbd5e1; }

  .footer { margin-top: 28px; padding-top: 8px; border-top: 1px solid #cbd5e1; font-size: 9.5px; color: #6b7280; text-align: center; line-height: 1.6; }

  .no-break { page-break-inside: avoid; }
</style>

{% set patient = frappe.get_doc("Patient", doc.patient) %}
{% set encounter = frappe.get_doc("Encounter", doc.encounter) if doc.encounter else None %}
{% set doctor = frappe.get_doc("Doctor", encounter.doctor) if encounter and encounter.doctor else None %}

{% set prescription = None %}
{% set rx_items = [] %}
{% if encounter %}
  {% set rx_list = frappe.get_all("Prescription", filters={"encounter": encounter.name}, fields=["name"], limit=1) %}
  {% if rx_list %}
    {% set prescription = frappe.get_doc("Prescription", rx_list[0].name) %}
    {% set rx_items = prescription.get("items") or [] %}
  {% endif %}
{% endif %}

{% set lab_tests = [] %}
{% if encounter %}
  {% set lab_tests = frappe.get_all("Lab Test", filters={"encounter": encounter.name}, fields=["name", "test_name", "status", "result"]) %}
{% endif %}

<div class="doc-print">

  <div class="lh">
    <table>
      <tr>
        <td style="width:70px;"><div class="logo">S</div></td>
        <td style="padding-left:14px;">
          <div class="name">STAR HOSPITAL</div>
          <div class="tag">Multi-Specialty Healthcare &middot; Coimbatore</div>
        </td>
        <td class="info">
          123 Hospital Road, Coimbatore, TN 641001<br>
          Tel: +91 80150 80105 &nbsp;&middot;&nbsp; info@starhospital.com<br>
          Reg No: SH-2020-001 &nbsp;&middot;&nbsp; GSTIN: 33AAACS1234A1Z5
        </td>
      </tr>
    </table>
  </div>

  <div class="doc-title">Bill Cum Prescription</div>

  <table class="meta">
    <tr>
      <td style="width:33%;"><span class="lbl">Bill No:</span> <b>{{ doc.name }}</b></td>
      <td style="width:33%;"><span class="lbl">Date:</span> <b>{{ frappe.utils.formatdate(doc.billing_date, "dd MMM yyyy") }}</b></td>
      <td style="width:33%;" class="num">
        <span class="lbl">Generated:</span> {{ frappe.utils.format_datetime(doc.creation, "dd MMM yyyy, hh:mm a") }}
      </td>
    </tr>
  </table>

  <div class="row no-break">
    <div class="col" style="width:50%; padding-right:10px;">
      <div class="sect-title">Patient Details</div>
      <div class="kv"><b>Name:</b> {{ patient.patient_name }}</div>
      <div class="kv"><b>Patient ID:</b> {{ doc.patient }}</div>
      <div class="kv"><b>Age / Gender:</b> {{ patient.age or "&mdash;" }} years &nbsp;&middot;&nbsp; {{ patient.gender or "&mdash;" }}</div>
      <div class="kv"><b>Phone:</b> {{ patient.phone or "&mdash;" }}</div>
      {% if patient.blood_group %}
      <div class="kv"><b>Blood Group:</b> {{ patient.blood_group }}</div>
      {% endif %}
    </div>
    <div class="col" style="width:50%; padding-left:10px; border-left:1px solid #e5e7eb;">
      <div class="sect-title">Consulting Physician</div>
      {% if doctor %}
        <div class="kv"><b>Doctor:</b> {{ doctor.doctor_name }}</div>
        <div class="kv"><b>Qualification:</b> {{ doctor.qualification or "MBBS" }}</div>
        <div class="kv"><b>Specialization:</b> {{ doctor.specialization or "&mdash;" }}</div>
      {% endif %}
      {% if encounter %}
        <div class="kv"><b>Encounter ID:</b> {{ encounter.name }}</div>
        {% if encounter.diagnosis %}
          <div class="kv"><b>Diagnosis:</b> {{ encounter.diagnosis }}</div>
        {% endif %}
        {% if encounter.chief_complaint %}
          <div class="kv"><b>Complaint:</b> {{ encounter.chief_complaint }}</div>
        {% endif %}
      {% endif %}
    </div>
  </div>

  {# Rx section - always show heading if prescription exists, even if no items #}
  {% if prescription %}
  <div class="sect no-break">
    <div class="sect-title"><span style="font-family:'Times New Roman',serif; font-style:italic; font-size:14px;">Rx</span> &nbsp; Prescribed Medications</div>
    {% if rx_items %}
    <table class="tbl">
      <thead>
        <tr>
          <th style="width:5%;" class="ctr">#</th>
          <th style="width:32%;">Medication</th>
          <th style="width:13%;">Dosage</th>
          <th style="width:13%;">Frequency</th>
          <th style="width:11%;">Duration</th>
          <th style="width:8%;" class="ctr">Qty</th>
          <th>Timing / Instructions</th>
        </tr>
      </thead>
      <tbody>
        {% for item in rx_items %}
          {% set med_name = item.medicine %}
          {% if item.medicine %}
            {% set med_doc = frappe.db.get_value("Medicine Master", item.medicine, ["medicine_name"], as_dict=True) %}
            {% if med_doc and med_doc.medicine_name %}
              {% set med_name = med_doc.medicine_name %}
            {% endif %}
          {% endif %}
        <tr>
          <td class="ctr">{{ loop.index }}</td>
          <td><b>{{ med_name or "&mdash;" }}</b></td>
          <td>{{ item.dosage or "&mdash;" }}</td>
          <td>{{ item.frequency or "&mdash;" }}</td>
          <td>{{ (item.duration_days|string + " days") if item.duration_days else "&mdash;" }}</td>
          <td class="ctr">{{ item.quantity or "&mdash;" }}</td>
          <td>{{ item.timing or "&mdash;" }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    {% else %}
    <div class="empty-note">No medications were prescribed in this encounter.</div>
    {% endif %}
  </div>
  {% endif %}

  {% if lab_tests %}
  <div class="sect no-break">
    <div class="sect-title">Lab Investigations</div>
    <table class="tbl">
      <thead>
        <tr>
          <th style="width:8%;" class="ctr">#</th>
          <th>Test Name</th>
          <th style="width:22%;">Status</th>
          <th>Result</th>
        </tr>
      </thead>
      <tbody>
        {% for t in lab_tests %}
        <tr>
          <td class="ctr">{{ loop.index }}</td>
          <td>{{ t.test_name }}</td>
          <td>{{ t.status }}</td>
          <td>
            {% if t.result %}
              {{ t.result }}
            {% elif t.status == "Completed" %}
              <span class="muted">Available &mdash; see report</span>
            {% elif t.status == "Sample Collected" %}
              <span class="muted">Awaiting analysis</span>
            {% elif t.status == "Ordered" %}
              <span class="muted">Sample pending</span>
            {% elif t.status == "Cancelled" %}
              <span class="muted">Cancelled</span>
            {% else %}
              <span class="muted">&mdash;</span>
            {% endif %}
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
  {% endif %}

  <div class="sect no-break">
    <div class="sect-title">Charges</div>
    <table class="tbl">
      <thead>
        <tr>
          <th style="width:6%;" class="ctr">#</th>
          <th>Description</th>
          <th class="num" style="width:18%;">Amount (&#8377;)</th>
        </tr>
      </thead>
      <tbody>
        {% set rownum = [0] %}
        {% if doc.consultation_fee and doc.consultation_fee > 0 %}
          {% if rownum.append(rownum.pop() + 1) %}{% endif %}
          <tr>
            <td class="ctr">{{ rownum[0] }}</td>
            <td>Consultation Fee</td>
            <td class="num">{{ "{:,.2f}".format(doc.consultation_fee) }}</td>
          </tr>
        {% endif %}
        {% if doc.medicine_charges and doc.medicine_charges > 0 %}
          {% if rownum.append(rownum.pop() + 1) %}{% endif %}
          <tr>
            <td class="ctr">{{ rownum[0] }}</td>
            <td>Medicine Charges</td>
            <td class="num">{{ "{:,.2f}".format(doc.medicine_charges) }}</td>
          </tr>
        {% endif %}
        {% if doc.lab_charges and doc.lab_charges > 0 %}
          {% if rownum.append(rownum.pop() + 1) %}{% endif %}
          <tr>
            <td class="ctr">{{ rownum[0] }}</td>
            <td>Lab Test Charges</td>
            <td class="num">{{ "{:,.2f}".format(doc.lab_charges) }}</td>
          </tr>
        {% endif %}
        {% if doc.other_charges and doc.other_charges > 0 %}
          {% if rownum.append(rownum.pop() + 1) %}{% endif %}
          <tr>
            <td class="ctr">{{ rownum[0] }}</td>
            <td>Other Charges</td>
            <td class="num">{{ "{:,.2f}".format(doc.other_charges) }}</td>
          </tr>
        {% endif %}
        {% if rownum[0] == 0 %}
          <tr>
            <td colspan="3" class="ctr muted" style="padding:14px;">No itemized charges</td>
          </tr>
        {% endif %}
      </tbody>
    </table>

    <table class="totals">
      <tr>
        <td class="lbl">Subtotal:</td>
        <td class="val">&#8377; {{ "{:,.2f}".format(doc.total_amount or 0) }}</td>
      </tr>
      {% if doc.discount and doc.discount > 0 %}
      <tr>
        <td class="lbl">Discount:</td>
        <td class="val">&ndash; &#8377; {{ "{:,.2f}".format(doc.discount) }}</td>
      </tr>
      {% endif %}
      <tr>
        <td class="lbl">GST:</td>
        <td class="val muted">Exempt &mdash; Healthcare Services</td>
      </tr>
      <tr class="gt">
        <td class="lbl">GRAND TOTAL</td>
        <td class="val">&#8377; {{ "{:,.2f}".format(doc.total_amount or 0) }}</td>
      </tr>
    </table>
  </div>

  <div class="pay-box no-break">
    <table>
      <tr>
        <td style="width:25%;">
          <div class="lbl">Total Amount</div>
          <div class="v">&#8377; {{ "{:,.2f}".format(doc.total_amount or 0) }}</div>
        </td>
        <td style="width:25%;">
          <div class="lbl">Amount Paid</div>
          <div class="v paid">&#8377; {{ "{:,.2f}".format(doc.amount_paid or 0) }}</div>
        </td>
        <td style="width:25%;">
          <div class="lbl">Pending</div>
          <div class="v pending">&#8377; {{ "{:,.2f}".format((doc.total_amount or 0) - (doc.amount_paid or 0)) }}</div>
        </td>
        <td style="width:25%;" class="ctr">
          {% if doc.payment_status == "Paid" %}
            <span class="stamp stamp-paid">Paid</span>
          {% elif doc.payment_status == "Partial Payment" %}
            <span class="stamp stamp-pending">Partial</span>
          {% else %}
            <span class="stamp stamp-unpaid">{{ doc.payment_status or "Unpaid" }}</span>
          {% endif %}
        </td>
      </tr>
    </table>
  </div>

  <div class="advice">
    <b>Patient Instructions:</b> Take prescribed medications as directed. Complete the full course.
    Follow up after 7 days or sooner if symptoms persist or worsen. For emergencies, contact +91 80150 80105.
    {% if encounter and encounter.follow_up_date %}
      <br><b>Follow-up Date:</b> {{ frappe.utils.formatdate(encounter.follow_up_date, "dd MMM yyyy") }}
    {% endif %}
  </div>

  <div class="sig-row">
    <div class="sig-block">
      <div class="sig-line">
        {% if doctor %}{{ doctor.doctor_name }}{% else %}Authorized Signatory{% endif %}
      </div>
      <div class="sig-meta">
        {% if doctor %}{{ doctor.qualification or "MBBS" }}{% endif %}
      </div>
      <div class="sig-meta">Authorized Signature</div>
    </div>
    <div style="clear:both;"></div>
  </div>

  <div class="footer">
    This is a computer-generated document and does not require a physical signature.<br>
    <b>Star Hospital</b> &middot; Reg No: SH-2020-001 &middot; GSTIN: 33AAACS1234A1Z5 &middot; A unit of Star Healthcare Pvt. Ltd.
  </div>

</div>'''


def run():
    pf = frappe.get_doc('Print Format', 'Hospital Bill A2B')
    pf.html = NEW_HTML
    pf.save()
    frappe.db.commit()
    print("Print format updated with field fixes!")
    print("Changes:")
    print("   1. Prescription columns: medicine, dosage, frequency, duration_days, quantity, timing")
    print("   2. Medicine name looked up via Link from Medicine Master")
    print("   3. Lab result: smart status-aware display")
    print("      - Completed (no result) -> 'Available - see report'")
    print("      - Sample Collected -> 'Awaiting analysis'")
    print("      - Ordered -> 'Sample pending'")
    print("      - Cancelled -> 'Cancelled'")
    print("   4. Empty prescription -> shows 'No medications were prescribed'")
