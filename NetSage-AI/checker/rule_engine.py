import re

def check_case(case):
    text = (case.get("symptom","") + "\n" + case.get("show_output","")).lower()
    findings = []

    rules = [
        ("vlan_missing", ["vlan 20", "show vlan brief", "vlan 20 is missing"], "VLAN 20 appears missing from the switch evidence."),
        ("wrong_vlan", ["access mode vlan", "wrong vlan"], "The access port appears assigned to the wrong VLAN."),
        ("trunk_vlan", ["vlans allowed on trunk", "not allowed"], "The required VLAN is not allowed on the trunk."),
        ("interface_down", ["administratively down", "disabled"], "An interface is administratively down/disabled."),
        ("route_missing", ["no route to", "no route", "missing route"], "The evidence indicates a missing destination route."),
        ("ospf_neighbor", ["no neighbors", "ospf neighbor"], "OSPF neighbor formation should be checked."),
        ("dhcp_pool", ["no available addresses", "dhcp pool"], "The DHCP pool appears exhausted."),
        ("dhcp_helper", ["no ip helper-address"], "A DHCP relay/helper configuration appears to be missing."),
        ("dns_timeout", ["dns request timed out"], "DNS requests are timing out."),
        ("dns_record", ["incorrect dns record", "expected:"], "The DNS record appears inconsistent with the expected address."),
        ("acl_deny", ["deny ip", "deny tcp", "show access-lists"], "An ACL deny rule may be blocking the traffic."),
        ("nat_missing", ["no ip nat inside source", "nat rule is missing"], "A NAT rule appears to be missing."),
        ("nat_inside", ["no ip nat inside"], "The interface may not be marked as NAT inside."),
        ("wireless_trunk", ["wireless vlan", "not allowed"], "The wireless VLAN appears absent from the trunk."),
        ("default_route", ["gateway of last resort is not set"], "A default route appears to be missing."),
    ]

    for key, needles, message in rules:
        if all(n in text for n in needles if n):
            findings.append({"rule": key, "finding": message})

    # Targeted checks from the known case evidence
    if "administratively down" in text:
        findings.append({"rule": "interface_down", "finding": "Interface is administratively down."})
    if "no ip helper-address" in text:
        findings.append({"rule": "dhcp_helper", "finding": "DHCP relay/helper is absent."})
    if "no ip nat inside" in text:
        findings.append({"rule": "nat_inside", "finding": "NAT inside role is absent."})
    if "no ip nat inside source" in text:
        findings.append({"rule": "nat_missing", "finding": "NAT source rule is absent."})

    return {
        "status": "FINDINGS" if findings else "NO_DETERMINISTIC_FINDING",
        "findings": findings
    }
