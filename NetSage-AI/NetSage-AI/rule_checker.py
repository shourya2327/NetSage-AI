def run_rule_checker(show_output, symptom=""):
    text = f"{show_output} {symptom}".lower()
    issues = []
    rules = [
        ("administratively down", "Interface Administratively Down", "High",
         "The show-command output contains 'administratively down'.",
         "Check the interface configuration and verify whether 'no shutdown' is required."),
        ("destination network absent", "Missing Route", "High",
         "The destination network is absent from routing information.",
         "Check static, default, or dynamic routing."),
        ("no route", "Missing Route", "High",
         "No route to the destination network was found.",
         "Run show ip route and verify routing configuration."),
        ("not allowed", "VLAN Not Allowed on Trunk", "High",
         "The required VLAN is not allowed on the trunk.",
         "Check show interfaces trunk and the allowed VLAN list."),
        ("0 available", "DHCP Pool Exhausted", "Medium",
         "The DHCP pool has no available addresses.",
         "Increase the pool or release unused leases."),
        ("dns server unreachable", "DNS Server Unreachable", "Medium",
         "The DNS server cannot be reached.",
         "Verify DNS server IP, gateway, and routing."),
        ("deny icmp", "ACL Blocking ICMP", "High",
         "The ACL explicitly denies ICMP traffic.",
         "Review ACL direction and security policy."),
        ("no translations", "Possible NAT Failure", "High",
         "No NAT translations are present.",
         "Check NAT inside/outside interfaces and NAT rules.")
    ]
    for keyword, issue, severity, evidence, suggestion in rules:
        if keyword in text:
            issues.append({"issue": issue, "severity": severity,
                           "evidence": evidence, "suggestion": suggestion})
    if not issues:
        issues.append({"issue": "No Rule Match", "severity": "Low",
                       "evidence": "No deterministic rule matched the provided evidence.",
                       "suggestion": "Collect additional show-command output."})
    return issues
