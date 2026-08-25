def diagnose_network(symptom, topology, show_output, rule_results):
    text = f"{symptom} {topology} {show_output}".lower()
    diagnosis = {
        "root_cause": "Insufficient evidence",
        "confidence": 50,
        "osi_layer": "Unknown",
        "concept_tag": "General",
        "next_commands": ["show running-config", "show ip interface brief"],
        "fix_steps": ["Collect additional evidence.", "Human reviewer must verify the diagnosis."],
        "verification_steps": ["Run relevant show commands again.", "Test connectivity using ping."]
    }
    if "administratively down" in text:
        diagnosis.update({"root_cause":"Network interface is administratively down","confidence":95,
        "osi_layer":"Layer 1-3","concept_tag":"Interface",
        "next_commands":["show ip interface brief","show running-config interface"],
        "fix_steps":["Review whether the interface should be active.","Use no shutdown only after human approval.","Verify interface status."]})
    elif "no route" in text or "destination network absent" in text:
        diagnosis.update({"root_cause":"Missing route to destination network","confidence":92,
        "osi_layer":"Layer 3","concept_tag":"Routing",
        "next_commands":["show ip route","show running-config"],
        "fix_steps":["Verify the intended path.","Check static, default, or dynamic routes.","Apply approved routing fix."]})
    elif "vlan" in text and ("missing" in text or "not allowed" in text):
        diagnosis.update({"root_cause":"VLAN configuration problem","confidence":90,
        "osi_layer":"Layer 2","concept_tag":"VLAN",
        "next_commands":["show vlan brief","show interfaces trunk"],
        "fix_steps":["Verify VLAN existence.","Check access port assignment.","Check trunk allowed VLAN list."]})
    elif "dhcp" in text and "0 available" in text:
        diagnosis.update({"root_cause":"DHCP address pool exhausted","confidence":94,
        "osi_layer":"Layer 7","concept_tag":"DHCP",
        "next_commands":["show ip dhcp pool","show ip dhcp binding"],
        "fix_steps":["Review address utilization.","Increase the pool if approved.","Verify client address assignment."]})
    elif "dns" in text and "unreachable" in text:
        diagnosis.update({"root_cause":"DNS server is unreachable","confidence":88,
        "osi_layer":"Layer 7","concept_tag":"DNS",
        "next_commands":["ping <dns-server-ip>","show ip route"],
        "fix_steps":["Verify DNS server IP.","Check connectivity.","Verify DNS configuration."]})
    elif "deny icmp" in text:
        diagnosis.update({"root_cause":"ACL is blocking ICMP traffic","confidence":95,
        "osi_layer":"Layer 3/4","concept_tag":"ACL",
        "next_commands":["show access-lists","show running-config"],
        "fix_steps":["Review security policy.","Verify ACL direction.","Modify only after human approval."]})
    elif "no translations" in text:
        diagnosis.update({"root_cause":"Possible NAT configuration failure","confidence":85,
        "osi_layer":"Layer 3","concept_tag":"NAT",
        "next_commands":["show ip nat translations","show ip nat statistics"],
        "fix_steps":["Check NAT inside interface.","Check NAT outside interface.","Verify NAT rules."]})
    evidence = [r["evidence"] for r in rule_results if r["issue"] != "No Rule Match"]
    diagnosis["evidence"] = evidence or ["Diagnosis is based on the provided symptom and available evidence."]
    diagnosis["human_review_required"] = True
    return diagnosis
